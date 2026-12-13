/*
 * Copyright (c) 1998-2000 Apple Computer, Inc. All rights reserved.
 *
 * @APPLE_LICENSE_HEADER_START@
 *
 * The contents of this file constitute Original Code as defined in and
 * are subject to the Apple Public Source License Version 1.1 (the
 * "License").  You may not use this file except in compliance with the
 * License.  Please obtain a copy of the License at
 * http://www.apple.com/publicsource and read it before using this file.
 *
 * This Original Code and all software distributed under the License are
 * distributed on an "AS IS" basis, WITHOUT WARRANTY OF ANY KIND, EITHER
 * EXPRESS OR IMPLIED, AND APPLE HEREBY DISCLAIMS ALL SUCH WARRANTIES,
 * INCLUDING WITHOUT LIMITATION, ANY WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE OR NON-INFRINGEMENT.  Please see the
 * License for the specific language governing rights and limitations
 * under the License.
 *
 * @APPLE_LICENSE_HEADER_END@
 */

/*
 * Snow Leopard reconstruction of the later closed ApplePMU power controller.
 * This remains a non-active source candidate under historical/reconstructions/.
 */

#include "IOPMUPwrController.h"
#include "IOPMUPowerSource.h"
#include "pmupriv.h"

#include <IOKit/IOPlatformExpert.h>
#include <IOKit/pwr_mgt/IOPM.h>
#include <IOKit/pwr_mgt/IOPMPrivate.h>
#include <IOKit/pwr_mgt/IOPMDeprecated.h>
#include <IOKit/pwr_mgt/IOPMPowerSourceList.h>
#include <IOKit/pwr_mgt/RootDomain.h>

#define super IOService

OSDefineMetaClassAndStructors(IOPMUPwrController, IOService)

bool
IOPMUPwrController::init(ApplePMU *driver)
{
    if (driver == NULL || !super::init()) {
        return false;
    }

    fPMU = driver;
    fPlatform = NULL;
    fPowerSources = NULL;
    fRootDomain = NULL;
    fBootEnvironment = 0;
    fLastEnvironment = 0;
    fEnvironmentInterruptRegistered = false;
    fPollingRequired = false;

    return true;
}

bool
IOPMUPwrController::createPowerSources(void)
{
    int count;

    if (fPlatform == NULL || fPMU == NULL) {
        return false;
    }

    count = fPlatform->numBatteriesSupported();
    if (count < 0 || count > 2) {
        /*
         * Apple's historical PMU battery transport and the later corroborating
         * implementation establish battery selectors 1 and 2 only.
         */
        return false;
    }

    fPowerSources = new IOPMPowerSourceList;
    if (fPowerSources == NULL) {
        return false;
    }
    fPowerSources->initialize();

    for (int index = 0; index < count; ++index) {
        IOPMUPowerSource *source = new IOPMUPowerSource;
        if (source == NULL) {
            return false;
        }

        if (!source->init(fPMU, (UInt8)(index + 1))) {
            source->release();
            return false;
        }

        if (!source->attach(this)) {
            source->release();
            return false;
        }

        if (!source->start(this)) {
            source->detach(this);
            source->release();
            return false;
        }

        if (fPowerSources->addToList(source) != kIOReturnSuccess) {
            source->stop(this);
            source->detach(this);
            source->release();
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
    IOPMPowerSource *source;

    if (fPowerSources == NULL) {
        return;
    }

    source = fPowerSources->firstInList();
    while (source != NULL) {
        IOPMPowerSource *next = fPowerSources->nextInList(source);

        source->stop(this);
        source->detach(this);
        fPowerSources->removeFromList(source);
        source = next;
    }

    fPowerSources->release();
    fPowerSources = NULL;
}

bool
IOPMUPwrController::start(IOService *provider)
{
    if (!super::start(provider)) {
        return false;
    }

    fPlatform = getPlatform();
    fRootDomain = getPMRootDomain();

    if (fPlatform == NULL || fRootDomain == NULL) {
        return false;
    }

    if (!createPowerSources()) {
        return false;
    }

    updatePowerSources();

    fPollingRequired =
        fPlatform->hasPrivPMFeature(kPMEnvironEventsPolledMask);

    if (!fPollingRequired) {
        fEnvironmentInterruptRegistered =
            fPMU->registerForPMUInterrupts(kPMUenvironmentInt,
                                           environmentCallback,
                                           this);
        if (!fEnvironmentInterruptRegistered) {
            return false;
        }
    }
    else {
        /*
         * Apple exposes the polling requirement but the published source does
         * not establish the closed provider's timer cadence.
         */
        setProperty("ApplePMUEnvironmentPollingRequired", kOSBooleanTrue);
    }

    getInitialSwitchState();
    registerService(0);

    return true;
}

void
IOPMUPwrController::stop(IOService *provider)
{
    if (fEnvironmentInterruptRegistered && fPMU != NULL) {
        fPMU->deRegisterClient(this, kPMUenvironmentInt);
        fEnvironmentInterruptRegistered = false;
    }

    super::stop(provider);
}

void
IOPMUPwrController::free(void)
{
    destroyPowerSources();

    super::free();
}

void
IOPMUPwrController::updatePowerSources(void)
{
    IOPMPowerSource *source;

    if (fPowerSources == NULL) {
        return;
    }

    source = fPowerSources->firstInList();
    while (source != NULL) {
        source->updateStatus();
        source = fPowerSources->nextInList(source);
    }
}

bool
IOPMUPwrController::externalPowerConnected(void)
{
    IOPMPowerSource *source;

    if (fPowerSources == NULL) {
        return false;
    }

    source = fPowerSources->firstInList();
    while (source != NULL) {
        if (source->externalConnected()) {
            return true;
        }
        source = fPowerSources->nextInList(source);
    }

    return false;
}

bool
IOPMUPwrController::powerAvailable(void)
{
    IOPMPowerSource *source;
    bool installedSourceFound = false;

    if (fPowerSources == NULL) {
        return true;
    }

    updatePowerSources();

    source = fPowerSources->firstInList();
    while (source != NULL) {
        if (source->batteryInstalled()) {
            installedSourceFound = true;

            if (source->externalConnected()
                || source->capacityPercentRemaining() > 0) {
                return true;
            }
        }

        source = fPowerSources->nextInList(source);
    }

    return !installedSourceFound;
}

void
IOPMUPwrController::notifyRootDomain(UInt32 message)
{
    if (fRootDomain != NULL) {
        fRootDomain->receivePowerNotification(message);
    }
}

void
IOPMUPwrController::getInitialSwitchState(void)
{
    UInt8 environment = 0;
    IOByteCount length = sizeof(environment);

    if (fPMU->sendMiscCommand(kPMUreadExtSwitches,
                              0,
                              NULL,
                              &length,
                              &environment) == kIOReturnSuccess
        && length >= sizeof(environment)) {
        fBootEnvironment = environment;
        fLastEnvironment = environment;
        fPlatform->setProperty("AppleExtSwitchBootState",
                               (UInt32)environment,
                               32);
    }
}

void
IOPMUPwrController::environmentCallback(IOService *client,
                                        UInt8 interruptMask,
                                        UInt32 length,
                                        UInt8 *buffer)
{
    IOPMUPwrController *controller;

    if ((interruptMask & kPMUenvironmentInt) == 0
        || client == NULL
        || buffer == NULL
        || length < 1) {
        return;
    }

    controller = OSDynamicCast(IOPMUPwrController, client);
    if (controller != NULL) {
        controller->handleEnvironmentInterrupt(buffer[0]);
    }
}

void
IOPMUPwrController::handleEnvironmentInterrupt(UInt8 environmentState)
{
    UInt8 changed = environmentState ^ fLastEnvironment;

    updatePowerSources();

    if (changed & kClamshellClosedEventMask) {
        if (environmentState & kClamshellClosedEventMask) {
            notifyRootDomain(kIOPMAllowSleep);

            if (fPlatform->hasPrivPMFeature(kPMClosedLidCausesSleepMask)) {
                notifyRootDomain(kIOPMSleepNow);
            }
        }
        else if (fPlatform->hasPrivPMFeature(kPMOpenLidPreventsSleepMask)) {
            notifyRootDomain(kIOPMPreventSleep);
        }
    }

    if (changed & kACPlugEventMask) {
        UInt32 message = kIOPMSetACAdaptorConnected;

        if (externalPowerConnected()) {
            message |= kIOPMSetValue;
        }

        notifyRootDomain(message);
    }

    if ((environmentState & kFrontPanelButtonEventMask) != 0) {
        notifyRootDomain(kIOPMSleepNow);
    }

    if (changed & kBatteryStatusEventMask) {
        if (!powerAvailable()) {
            notifyRootDomain(kIOPMSleepNow);
        }
    }

    fLastEnvironment = environmentState;
}
