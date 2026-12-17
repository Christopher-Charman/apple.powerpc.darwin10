/*
 * Non-active AppleToonieAudio source reconstruction for PowerPC Snow Leopard.
 *
 * ABI source: AppleOnboardAudio-258.3.1 AudioHardwareObjectInterface.
 * Behavioral evidence: Linux v2.6.32 snd-aoa Toonie driver.
 * No Linux implementation code is copied into this reconstruction.
 */

#ifndef _RECONSTRUCTED_APPLETOONIEAUDIO_H
#define _RECONSTRUCTED_APPLETOONIEAUDIO_H

#include "AudioHardwareObjectInterface.h"

class AppleToonieAudio : public AudioHardwareObjectInterface
{
    OSDeclareDefaultStructors(AppleToonieAudio);

public:
    virtual bool start(IOService *provider);
    virtual void initPlugin(PlatformInterface *inPlatformObject);
    virtual bool preDMAEngineInit();

    virtual bool hasHardwareVolume();

    virtual IOReturn performSetPowerState(
        UInt32 currentPowerState,
        UInt32 pendingPowerState
    );

    virtual IOReturn setSampleRate(UInt32 sampleRate);
    virtual IOReturn setSampleDepth(UInt32 sampleDepth);

    virtual IOReturn requestSleepTime(UInt32 *microsecondsUntilComplete);

    virtual IOReturn getPluginState(HardwarePluginDescriptorPtr outState);
    virtual IOReturn setPluginState(HardwarePluginDescriptorPtr inState);
    virtual HardwarePluginType getPluginType();
};

#endif
