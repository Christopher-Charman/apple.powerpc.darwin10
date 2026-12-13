/*
 * Copyright (c) 1998-2000 Apple Computer, Inc. All rights reserved.
 *
 * Reconstructed Snow Leopard ApplePMU power-controller interface.
 *
 * Apple source establishes the PMU provider relationship and Snow power-source
 * API.  OpenPMU is pinned only as behavioral evidence for the later closed
 * environment-controller lifecycle; this candidate remains non-active.
 */

#include <IOKit/IOPlatformExpert.h>
#include <IOKit/IOWorkLoop.h>
#include <IOKit/IOTimerEventSource.h>
#include <IOKit/pwr_mgt/IOPM.h>
#include <IOKit/pwr_mgt/IOPMDeprecated.h>
#include <IOKit/pwr_mgt/IOPMPowerSource.h>
#include <IOKit/pwr_mgt/IOPMPowerSourceList.h>
#include <IOKit/pwr_mgt/RootDomain.h>

#include "IOPMUPwrController.h"
#include "IOPMUPowerSource.h"
#include "pmupriv.h"
#include "pmumisc.h"

#define super IOService
OSDefineMetaClassAndStructors(IOPMUPwrController, IOService)

bool
IOPMUPwrController::init(OSDictionary *properties, ApplePMU *driver)
{
    if (driver == NULL || !super::init(properties)) {
        return false;
    }

    fPMU = driver;
    fPlatform = NULL;
    fPowerSources = NULL;
    fBootEnvIntData = 0;
    fLastEnvIntData = 0;
    fInterruptRegistered = false;
    fDeferredWorkLoop = NULL;
    fPowerUpdateTimer = NULL;
    return true;
}

bool
IOPMUPwrController::start(IOService *provider)
{
    if (!super::start(provider) || fPMU == NULL) {
        return false;
    }

    fPlatform = IOPlatformExpert::getPlatform();
    if (fPlatform == NULL || !createPowerSources()) {
        return false;
    }

    // PMU client callbacks run synchronously on ApplePMU's transport workloop.
    // Battery reads issue synchronous sendMiscCommand() requests back to that
    // workloop, so refresh them on a separate workloop after callback return.
    if (!createDeferredRefresh()) {
        destroyPowerSources();
        return false;
    }

    if (!fPMU->registerForPMUInterrupts(kPMUenvironmentInt,
                                         powerCallback,
                                         this)) {
        destroyDeferredRefresh();
        destroyPowerSources();
        return false;
    }
    fInterruptRegistered = true;

    getInitialSwitchState();

    // Snow battery providers are ordinary IOService children.  Publishing the
    // controller mirrors Snow's AppleSmartBatteryManager lifecycle while the
    // individual IOPMPowerSource objects are registered below.
    registerService(0);
    return true;
}

void
IOPMUPwrController::stop(IOService *provider)
{
    if (fInterruptRegistered && fPMU != NULL) {
        fPMU->deRegisterClient(this, kPMUenvironmentInt);
        fInterruptRegistered = false;
    }

    destroyDeferredRefresh();
    destroyPowerSources();
    fPlatform = NULL;
    super::stop(provider);
}

bool
IOPMUPwrController::createPowerSources(void)
{
    int count;
    IOPMUPowerSource *source;

    if (fPowerSources != NULL) {
        return true;
    }

    fPowerSources = new IOPMPowerSourceList;
    if (fPowerSources == NULL) {
        return false;
    }
    fPowerSources->initialize();

    count = fPlatform->numBatteriesSupported();
    if (count < 0) {
        count = 0;
    }

    // Apple's published PMU battery transport and historical serializer expose
    // battery selectors 1 and 2.  Do not invent selectors beyond that contract.
    if (count > 2) {
        count = 2;
    }

    for (int index = 0; index < count; index++) {
        source = new ApplePMUPowerSource;;
        if (source == NULL) {
            destroyPowerSources();
            return false;
        }
        if (!source->init(fPMU, (UInt8)(index + 1))) {
            source->release();
            destroyPowerSources();
            return false;
        }
        if (!source->attach(this)) {
            source->release();
            destroyPowerSources();
            return false;
        }
        if (!source->start(this)) {
            source->detach(this);
            source->release();
            destroyPowerSources();
            return false;
        }

        if (fPowerSources->addToList(source) != kIOReturnSuccess) {
            source->stop(this);
            source->detach(this);
            source->release();
            destroyPowerSources();
            return false;
        }

        source->registerService(0);
        source->updateStatus();
    }

    return true;
}

void
IOPMUPwrController::destroyPowerSources(void)
{
    ApplePMUPowerSource *source;

    if (fPowerSources == NULL) {
        return;
    }

    while ((source =
            OSDynamicCast(IOPMUPowerSource,
                          fPowerSources->firstInList())) != NULL) {
        source->stop(this);
        source->detach(this);
        fPowerSources->removeFromList(source);
    }

    fPowerSources->release();
    fPowerSources = NULL;
}

bool
IOPMUPwrController::createDeferredRefresh(void)
{
    if (fDeferredWorkLoop != NULL || fPowerUpdateTimer != NULL) {
        return false;
    }

    fDeferredWorkLoop = IOWorkLoop::workLoop();
    if (fDeferredWorkLoop == NULL) {
        return false;
    }

    fPowerUpdateTimer =
        IOTimerEventSource::timerEventSource(this, powerUpdateTimerFired);
    if (fPowerUpdateTimer == NULL ||
        fDeferredWorkLoop->addEventSource(fPowerUpdateTimer) !=
            kIOReturnSuccess) {
        destroyDeferredRefresh();
        return false;
    }

    return true;
}

void
IOPMUPwrController::destroyDeferredRefresh(void)
{
    if (fPowerUpdateTimer != NULL) {
        fPowerUpdateTimer->cancelTimeout();
        if (fDeferredWorkLoop != NULL) {
            fDeferredWorkLoop->removeEventSource(fPowerUpdateTimer);
        }
        fPowerUpdateTimer->release();
        fPowerUpdateTimer = NULL;
    }

    if (fDeferredWorkLoop != NULL) {
        fDeferredWorkLoop->release();
        fDeferredWorkLoop = NULL;
    }
}

void
IOPMUPwrController::schedulePowerSourceRefresh(void)
{
    if (fPowerUpdateTimer != NULL) {
        // A separate workloop is essential here: updateStatus() synchronously
        // sends PMU commands, so executing it on ApplePMU's callback workloop
        // would deadlock the command queue.
        fPowerUpdateTimer->setTimeoutMS(1);
    }
}

void
IOPMUPwrController::powerUpdateTimerFired(OSObject *owner,
                                           IOTimerEventSource *sender)
{
    IOPMUPwrController *controller =
        OSDynamicCast(IOPMUPwrController, owner);
    IOPMrootDomain *root;

    (void)sender;

    if (controller == NULL) {
        return;
    }

    controller->updatePowerSources();

    root = getPMRootDomain();
    if (root != NULL && !controller->powerAvailable()) {
        root->receivePowerNotification(kIOPMPowerEmergency);
    }
}

void
IOPMUPwrController::updatePowerSources(void)
{
    IOPMPowerSource *source;

    if (fPowerSources == NULL) {
        return;
    }

    source = OSDynamicCast(IOPMUPowerSource,
                           fPowerSources->firstInList());
    while (source != NULL) {
        source->updateStatus();
        source = OSDynamicCast(IOPMUPowerSource,
                               fPowerSources->nextInList(source));
    }
}

bool
IOPMUPwrController::powerAvailable(void)
{
    IOPMPowerSource *source;
    bool installedSource = false;

    if (fPowerSources == NULL) {
        return true;
    }

    source = OSDynamicCast(IOPMUPowerSource,
                           fPowerSources->firstInList());
    while (source != NULL) {
        if (source->batteryInstalled()) {
            installedSource = true;

            if (source->externalConnected() ||
                source->capacityPercentRemaining() > 0) {
                return true;
            }
        }

        source = OSDynamicCast(IOPMUPowerSource,
                               fPowerSources->nextInList(source));
    }

    // A running system with no installed PMU battery is necessarily externally
    // powered.  Only an installed, depleted set is treated as unavailable.
    return !installedSource;
}

void
IOPMUPwrController::powerCallback(IOService *client,
                                  UInt8 interruptMask,
                                  UInt32 length,
                                  UInt8 *buffer)
{
    IOPMUPwrController *controller =
        OSDynamicCast(IOPMUPwrController, client);

    if (controller == NULL ||
        (interruptMask & kPMUenvironmentInt) == 0 ||
        length < 1 ||
        buffer == NULL) {
        return;
    }

    controller->handleEnvInterrupt(buffer[0]);
}

void
IOPMUPwrController::handleEnvInterrupt(UInt8 envIntData)
{
    UInt8 changedIntBits = envIntData ^ fLastEnvIntData;
    IOPMrootDomain *root = getPMRootDomain();

    if (root != NULL &&
        (changedIntBits & kClamshellClosedEventMask) != 0) {
        root->receivePowerNotification(
            (envIntData & kClamshellClosedEventMask) != 0
                ? kIOPMClamshellClosed
                : kIOPMClamshellOpened);
    }

    if ((changedIntBits & kACPlugEventMask) != 0 ||
        (envIntData & kBatteryStatusEventMask) != 0) {
        schedulePowerSourceRefresh();
    }

    if (root != NULL &&
        (envIntData & kFrontPanelButtonEventMask) != 0) {
        root->receivePowerNotification(kIOPMPowerButton);
    }

    fLastEnvIntData = envIntData;
}

void
IOPMUPwrController::getInitialSwitchState(void)
{
    IOByteCount readLength = sizeof(fBootEnvIntData);
    IOReturn result;

    if (fPMU == NULL) {
        return;
    }

    result = fPMU->sendMiscCommand(kPMUreadExtSwitches,
                                   0,
                                   NULL,
                                   &readLength,
                                   &fBootEnvIntData);
    if (result == kIOReturnSuccess && readLength >= 1) {
        if (fPlatform != NULL) {
            fPlatform->setProperty("AppleExtSwitchBootState",
                                   fBootEnvIntData,
                                   32);
        }
        fLastEnvIntData = fBootEnvIntData;
    }
}
