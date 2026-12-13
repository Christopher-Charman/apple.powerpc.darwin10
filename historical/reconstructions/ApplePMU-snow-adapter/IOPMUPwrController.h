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
 * Apple source defines the public PowerPC environment masks, root-domain
 * notification API, platform battery count and IOPMPowerSource lifecycle.
 * OpenDarwin/XPostFacto is pinned only as behavioral evidence.
 */

#ifndef _IOPMUPWRCONTROLLER_H
#define _IOPMUPWRCONTROLLER_H

#include <IOKit/IOService.h>

class ApplePMU;
class IOPlatformExpert;
class IOPMPowerSourceList;
class IOPMrootDomain;

class IOPMUPwrController : public IOService
{
    OSDeclareDefaultStructors(IOPMUPwrController)

private:
    ApplePMU *fPMU;
    IOPlatformExpert *fPlatform;
    IOPMPowerSourceList *fPowerSources;
    IOPMrootDomain *fRootDomain;
    UInt8 fBootEnvironment;
    UInt8 fLastEnvironment;
    bool fEnvironmentInterruptRegistered;
    bool fPollingRequired;

    bool createPowerSources(void);
    void destroyPowerSources(void);
    void updatePowerSources(void);
    bool powerAvailable(void);
    bool externalPowerConnected(void);
    void getInitialSwitchState(void);
    void handleEnvironmentInterrupt(UInt8 environmentState);
    void notifyRootDomain(UInt32 message);

    static void environmentCallback(IOService *client,
                                    UInt8 interruptMask,
                                    UInt32 length,
                                    UInt8 *buffer);

public:
    bool init(ApplePMU *driver);
    virtual bool start(IOService *provider);
    virtual void stop(IOService *provider);
    virtual void free(void);
};

#endif
