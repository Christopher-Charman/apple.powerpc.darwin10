/*
 * Reconstructed Snow Leopard ApplePMU power-source interface.
 *
 * The PMU command and response formats are retained from Apple APSL source.
 * Snow's public IOPMPowerSource contract is authoritative for publication.
 * OpenDarwin/XPostFacto is pinned only as evidence for the later closed PMU
 * battery response interpretation.
 */

#include "IOPMUPowerSource.h"
#include "pmupriv.h"

#include <IOKit/pwr_mgt/IOPM.h>
#include <IOKit/IOLib.h>
#include <libkern/c++/OSDictionary.h>
#include <libkern/c++/OSNumber.h>

#define super IOPMPowerSource

OSDefineMetaClassAndStructors(ApplePMUPowerSource, IOPMPowerSource)

enum {
    kPMUSOBChargerInPlaceBit = 0,
    kPMUSOBHighChargeBit = 1,
    kPMUSOBBatteryInstalledBit = 2
};

enum {
    kPMULowBatteryWarningMinutes = 10
};

bool
ApplePMUPowerSource::init(ApplePMU *driver, UInt8 batteryIndex)
{
    if (driver == NULL || batteryIndex == 0) {
        return false;
    }

    if (!super::init()) {
        return false;
    }

    fPMU = driver;
    fBatteryIndex = batteryIndex;

    return true;
}

void
ApplePMUPowerSource::rebuildLegacyBatteryInfo(void)
{
    OSDictionary *legacy;
    OSNumber *flagsNumber;
    UInt32 flags = 0;
    OSObject *value;

    legacy = OSDictionary::withCapacity(5);
    if (legacy == NULL) {
        return;
    }

    if (externalConnected()) {
        flags |= kIOPMACInstalled;
    }
    if (batteryInstalled()) {
        flags |= kIOPMBatteryInstalled;
    }
    if (isCharging()) {
        flags |= kIOPMBatteryCharging;
    }

    flagsNumber = OSNumber::withNumber(flags, 32);
    if (flagsNumber != NULL) {
        legacy->setObject(kIOBatteryFlagsKey, flagsNumber);
        flagsNumber->release();
    }

    value = properties->getObject(kIOPMPSCurrentCapacityKey);
    if (value != NULL) {
        legacy->setObject(kIOBatteryCurrentChargeKey, value);
    }

    value = properties->getObject(kIOPMPSMaxCapacityKey);
    if (value != NULL) {
        legacy->setObject(kIOBatteryCapacityKey, value);
    }

    value = properties->getObject(kIOPMPSVoltageKey);
    if (value != NULL) {
        legacy->setObject(kIOBatteryVoltageKey, value);
    }

    value = properties->getObject(kIOPMPSAmperageKey);
    if (value != NULL) {
        legacy->setObject(kIOBatteryAmperageKey, value);
    }

    setLegacyIOBatteryInfo(legacy);
    legacy->release();
}

void
ApplePMUPowerSource::updateStatus(void)
{
    UInt8 batteryInfo[16];
    UInt8 which;
    UInt8 flags;
    UInt32 currentCapacity;
    UInt32 maxCapacity;
    UInt32 voltage;
    SInt32 amperage;
    SInt32 timeRemainingMinutes;
    bool installed;
    bool externalConnected;
    bool charging;
    bool warnLevel;
    bool criticalLevel;
    IOByteCount length;
    IOReturn result;

    if (fPMU == NULL) {
        return;
    }

    bzero(batteryInfo, sizeof(batteryInfo));
    which = fBatteryIndex;
    length = sizeof(batteryInfo);

    result = fPMU->sendMiscCommand(kPMUGetSOB,
                                   sizeof(which),
                                   &which,
                                   &length,
                                   batteryInfo);
    if (result != kIOReturnSuccess || length < 6) {
        return;
    }

    flags = batteryInfo[1];

    switch (batteryInfo[0]) {
        case 3:
        case 4:
            currentCapacity = batteryInfo[2];
            maxCapacity = batteryInfo[3];
            amperage = (SInt8)batteryInfo[4];
            voltage = batteryInfo[5];
            break;

        case 5:
            if (length < 10) {
                return;
            }
            currentCapacity = ((UInt32)batteryInfo[2] << 8)
                            | (UInt32)batteryInfo[3];
            maxCapacity = ((UInt32)batteryInfo[4] << 8)
                        | (UInt32)batteryInfo[5];
            amperage = (SInt16)(((UInt16)batteryInfo[6] << 8)
                              | (UInt16)batteryInfo[7]);
            voltage = ((UInt32)batteryInfo[8] << 8)
                    | (UInt32)batteryInfo[9];
            break;

        default:
            return;
    }

    installed = (flags & (1U << kPMUSOBBatteryInstalledBit)) != 0;
    externalConnected =
        (flags & (1U << kPMUSOBChargerInPlaceBit)) != 0;
    charging = externalConnected && (amperage > 0);

    timeRemainingMinutes = 0;
    if (installed && !externalConnected && amperage < 0) {
        UInt64 numerator = (UInt64)currentCapacity * 60ULL;
        UInt32 dischargeRate = (UInt32)(-amperage);

        if (dischargeRate != 0) {
            UInt64 minutes = numerator / dischargeRate;
            timeRemainingMinutes =
                (minutes > 0x7FFFFFFFULL) ? 0x7FFFFFFF : (SInt32)minutes;
        }
    }

    warnLevel = installed
        && !externalConnected
        && amperage < 0
        && timeRemainingMinutes > 0
        && timeRemainingMinutes < kPMULowBatteryWarningMinutes;

    criticalLevel = installed && (currentCapacity == 0);

    setExternalConnected(externalConnected);
    setBatteryInstalled(installed);
    setIsCharging(charging);
    setAtWarnLevel(warnLevel);
    setAtCriticalLevel(criticalLevel);
    setCurrentCapacity(currentCapacity);
    setMaxCapacity(maxCapacity);
    setTimeRemaining(timeRemainingMinutes);
    setAmperage(amperage);
    setVoltage(voltage);
    setLocation((int)fBatteryIndex - 1);

    /*
     * SMBusHighCharge exists in the corroborating later response layout, but
     * no Apple source establishes it as Snow's ExternalChargeCapable meaning.
     * Do not manufacture that mapping here.
     */
    (void)kPMUSOBHighChargeBit;

    rebuildLegacyBatteryInfo();
    super::updateStatus();
}
