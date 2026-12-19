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
 * Snow compatibility surface reconstructed from Apple's published
 * AppleCudaUserClient. AppleCuda explicitly accepts the ApplePMU user-client
 * cookie and implements these legacy redirects for Energy Saver compatibility.
 */

#include <IOKit/IOMessage.h>
#include <IOKit/pwr_mgt/IOPM.h>

#include "pmupriv.h"
#include "ApplePMUUserClient.h"

#ifndef NULL
#define NULL 0
#endif

#define super IOUserClient

OSDefineMetaClassAndStructors(ApplePMUUserClient, IOUserClient)

ApplePMUUserClient *
ApplePMUUserClient::withTask(task_t owningTask)
{
    ApplePMUUserClient * client = new ApplePMUUserClient;

    if (client != NULL) {
        if (client->init() == false) {
            client->release();
            client = NULL;
        }
    }

    if (client != NULL) {
        client->fTask = owningTask;
    }

    return client;
}

bool
ApplePMUUserClient::start(IOService * provider)
{
    bool result = false;

    theInterface = OSDynamicCast(ApplePMU, provider);
    if (theInterface != NULL) {
        result = super::start(provider);
    }

    return result;
}

IOReturn
ApplePMUUserClient::clientClose(void)
{
    if (theInterface != NULL) {
        detach(theInterface);
        theInterface = NULL;
    }

    return kIOReturnSuccess;
}

IOReturn
ApplePMUUserClient::clientDied(void)
{
    return clientClose();
}

IOReturn
ApplePMUUserClient::connectClient(IOUserClient * client)
{
    (void)client;
    return kIOReturnSuccess;
}

IOReturn
ApplePMUUserClient::registerNotificationPort(mach_port_t port, UInt32 type)
{
    (void)port;
    (void)type;
    return kIOReturnUnsupported;
}

IOReturn
ApplePMUUserClient::setProperties(OSObject * properties)
{
    OSDictionary * dict = OSDynamicCast(OSDictionary, properties);
    OSData * data;

    if ((dict == NULL) || (theInterface == NULL)) {
        return kIOReturnBadArgument;
    }

    // Snow AppleCuda accepted the ApplePMU cookie specifically so the Energy
    // Saver Auto-Restart control could continue to set this legacy property.
    if ((data = OSDynamicCast(OSData, dict->getObject("FileServer"))) != NULL) {
        if (data->getLength() < sizeof(UInt8)) {
            return kIOReturnBadArgument;
        }
        UInt8 enabled = *((UInt8 *)data->getBytesNoCopy());
        return theInterface->setFileServerMode(enabled != 0);
    }

    // Preserve the old SleepNow property as a root-domain demand-sleep request,
    // not a direct low-level PMU sleep transaction.
    if ((data = OSDynamicCast(OSData, dict->getObject("SleepNow"))) != NULL) {
        if (data->getLength() < sizeof(UInt8)) {
            return kIOReturnBadArgument;
        }
        UInt8 requested = *((UInt8 *)data->getBytesNoCopy());
        if (requested != 0) {
            theInterface->demandSleepNow();
        }
        return kIOReturnSuccess;
    }

    // Official Snow AppleCuda compatibility behavior: old callers that set
    // ApplePMU AutoWake/AutoPower properties are redirected to the
    // PowerManagement configd listener, which re-enters the modern
    // IOPMSchedulePowerEvent/root-domain settings path.
    if ((data = OSDynamicCast(OSData, dict->getObject("AutoWake"))) != NULL) {
        UInt32 newTime = 0;
        if (data->getLength() == sizeof(UInt32)) {
            newTime = *((UInt32 *)data->getBytesNoCopy());
        }
        theInterface->messageClients(kIOPMUMessageLegacyAutoWake,
                                     (void *)(unsigned long)newTime);
        return kIOReturnSuccess;
    }

    if ((data = OSDynamicCast(OSData, dict->getObject("AutoPower"))) != NULL) {
        UInt32 newTime = 0;
        if (data->getLength() == sizeof(UInt32)) {
            newTime = *((UInt32 *)data->getBytesNoCopy());
        }
        theInterface->messageClients(kIOPMUMessageLegacyAutoPower,
                                     (void *)(unsigned long)newTime);
        return kIOReturnSuccess;
    }

    // Snow AppleCuda also retains private direct-programming endpoints for
    // PowerManagement-era clients. Their UInt32 payload is relative seconds;
    // malformed lengths are treated as zero, matching AppleCuda.
    if ((data = OSDynamicCast(OSData, dict->getObject("AutoWakePriv"))) != NULL) {
        UInt32 newTime = 0;
        if (data->getLength() == sizeof(UInt32)) {
            newTime = *((UInt32 *)data->getBytesNoCopy());
        }
        (void)theInterface->setWakeTime(newTime);
        return kIOReturnSuccess;
    }

    if ((data = OSDynamicCast(OSData, dict->getObject("AutoPowerPriv"))) != NULL) {
        UInt32 newTime = 0;
        if (data->getLength() == sizeof(UInt32)) {
            newTime = *((UInt32 *)data->getBytesNoCopy());
        }
        (void)theInterface->setPowerOnTime(newTime);
        return kIOReturnSuccess;
    }

    // Snow AppleCuda accepts a WakeOnRing OSData property only to report
    // that the legacy operation is unsupported. Preserve that compatibility
    // result without inferring or programming any PMU modem-ring hardware path.
    if ((data = OSDynamicCast(OSData, dict->getObject("WakeOnRing"))) != NULL) {
        return kIOReturnUnsupported;
    }

    return kIOReturnBadArgument;
}
