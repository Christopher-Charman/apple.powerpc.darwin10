/*
 * Copyright (c) 1998-2000 Apple Computer, Inc. All rights reserved.
 *
 * Reconstructed Snow Leopard ApplePMU power-controller interface.
 *
 * The original IOPMUPwrController class/provider relationship comes from
 * Apple's published APSL ApplePMU source.  Snow XNU supplies the active
 * IOPMPowerSource and IOService lifecycle.  The later closed PMU controller
 * behavior is reconstructed with pinned OpenPMU evidence only where Apple did
 * not publish the corresponding implementation.
 */

#ifndef _IOPMUPWRCONTROLLER_H
#define _IOPMUPWRCONTROLLER_H

#include <IOKit/IOService.h>

class ApplePMU;
class IOPlatformExpert;
class IOPMPowerSourceList;
class IOWorkLoop;
class IOTimerEventSource;

class IOPMUPwrController : public IOService
{
    OSDeclareDefaultStructors(IOPMUPwrController)

private:
    ApplePMU *fPMU;
    IOPlatformExpert *fPlatform;
    IOPMPowerSourceList *fPowerSources;
    UInt8 fBootEnvIntData;
    UInt8 fLastEnvIntData;
    bool fInterruptRegistered;
    IOWorkLoop *fDeferredWorkLoop;
    IOTimerEventSource *fPowerUpdateTimer;

    bool createPowerSources(void);
    void destroyPowerSources(void);
    bool createDeferredRefresh(void);
    void destroyDeferredRefresh(void);
    void schedulePowerSourceRefresh(void);
    void getInitialSwitchState(void);
    bool powerAvailable(void);
    void handleEnvInterrupt(UInt8 envIntData);

    static void powerUpdateTimerFired(OSObject *owner,
                                      IOTimerEventSource *sender);

    static void powerCallback(IOService *client,
                              UInt8 interruptMask,
                              UInt32 length,
                              UInt8 *buffer);

public:
    bool init(OSDictionary *properties, ApplePMU *driver);
    virtual bool start(IOService *provider);
    virtual void stop(IOService *provider);
    void updatePowerSources(void);
};

#endif
