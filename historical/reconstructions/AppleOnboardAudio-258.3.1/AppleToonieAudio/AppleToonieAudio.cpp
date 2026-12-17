/*
 * Non-active AppleToonieAudio source reconstruction for PowerPC Snow Leopard.
 *
 * Apple published the target, personality and include-only source stubs but not
 * the class implementation.  This independent implementation follows Apple's
 * AudioHardwareObjectInterface ABI.  Hardware behavior is limited to facts
 * independently documented by the Linux v2.6.32 snd-aoa Toonie driver:
 * Toonie is an output-only DAC with no codec control bus programming, supports
 * 16/24-bit samples at 32/44.1/48/88.2/96 kHz, and needs no codec-specific
 * suspend/resume sequence.
 *
 * No Linux implementation code is copied here.
 */

#include "AppleToonieAudio.h"

#define super AudioHardwareObjectInterface

OSDefineMetaClassAndStructors(AppleToonieAudio, AudioHardwareObjectInterface)

bool AppleToonieAudio::start(IOService *provider)
{
    if (0 == provider || !super::start(provider)) {
        return false;
    }

    mAudioDeviceProvider = provider;
    if (!provider->open(this, kFamilyOption_OpenMultiple)) {
        mAudioDeviceProvider = 0;
        return false;
    }

    return true;
}

bool AppleToonieAudio::willTerminate(IOService *provider, IOOptionBits options)
{
    bool result = super::willTerminate(provider, options);

    if (0 != provider && provider == mAudioDeviceProvider) {
        provider->close(this);
        mAudioDeviceProvider = 0;
    }

    return result;
}

bool AppleToonieAudio::requestTerminate(IOService *provider, IOOptionBits options)
{
    return super::requestTerminate(provider, options);
}

void AppleToonieAudio::initPlugin(PlatformInterface *inPlatformObject)
{
    mPlatformInterface = inPlatformObject;
}

bool AppleToonieAudio::preDMAEngineInit()
{
    return 0 != mPlatformInterface;
}

bool AppleToonieAudio::hasHardwareVolume()
{
    /*
     * Toonie exposes no codec volume register/control path.  Returning false
     * selects AppleOnboardAudio's existing software-output-volume path.
     */
    return false;
}

IOReturn AppleToonieAudio::performSetPowerState(
    UInt32 currentPowerState,
    UInt32 pendingPowerState
)
{
#pragma unused (currentPowerState)

    mPluginCurrentPowerState = pendingPowerState;
    return kIOReturnSuccess;
}

IOReturn AppleToonieAudio::setSampleRate(UInt32 sampleRate)
{
    switch (sampleRate) {
        case 32000:
        case 44100:
        case 48000:
        case 88200:
        case 96000:
            return kIOReturnSuccess;
        default:
            return kIOReturnBadArgument;
    }
}

IOReturn AppleToonieAudio::setSampleDepth(UInt32 sampleDepth)
{
    return (16 == sampleDepth || 24 == sampleDepth)
        ? kIOReturnSuccess
        : kIOReturnBadArgument;
}

IOReturn AppleToonieAudio::requestSleepTime(UInt32 *microsecondsUntilComplete)
{
    /*
     * There is no codec-specific register flush or reset sequence to wait for.
     * Preserve the accumulated provider delay unchanged.
     */
    return 0 != microsecondsUntilComplete
        ? kIOReturnSuccess
        : kIOReturnBadArgument;
}

IOReturn AppleToonieAudio::getPluginState(HardwarePluginDescriptorPtr outState)
{
    if (0 == outState) {
        return kIOReturnBadArgument;
    }

    /*
     * Apple's published HardwarePluginType did not include a Toonie value.
     * Do not invent one in this isolated reconstruction.  Runtime plug-in
     * selection is by the canonical AOAAttributes/PluginID personality.
     */
    outState->hardwarePluginType = kCodec_Unknown;
    outState->registerCacheSize = 0;
    outState->recoveryRequest = 0;

    return kIOReturnSuccess;
}

IOReturn AppleToonieAudio::setPluginState(HardwarePluginDescriptorPtr inState)
{
    if (0 == inState || 0 != inState->registerCacheSize) {
        return kIOReturnBadArgument;
    }

    return kIOReturnSuccess;
}

HardwarePluginType AppleToonieAudio::getPluginType()
{
    return kCodec_Unknown;
}
