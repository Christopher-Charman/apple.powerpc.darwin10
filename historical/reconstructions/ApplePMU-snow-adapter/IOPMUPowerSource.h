/*
 * Reconstructed Snow Leopard ApplePMU power-source interface.
 *
 * Apple implementation/protocol authority comes from published APSL ApplePMU
 * and Snow IOPMPowerSource sources. OpenDarwin/XPostFacto is used only as
 * pinned behavioral evidence for the later closed provider boundary.
 */

#ifndef _APPLEPMUPOWERSOURCE_H
#define _APPLEPMUPOWERSOURCE_H

#include <IOKit/pwr_mgt/IOPMPowerSource.h>

class ApplePMU;

class ApplePMUPowerSource : public IOPMPowerSource
{
    OSDeclareDefaultStructors(ApplePMUPowerSource)

private:
    ApplePMU *fPMU;
    UInt8 fBatteryIndex;

    void rebuildLegacyBatteryInfo(void);

public:
    bool init(ApplePMU *driver, UInt8 batteryIndex);
    virtual void updateStatus(void);
};

#endif
