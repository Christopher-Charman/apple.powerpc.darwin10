# AppleiSubEngine optional-provider source boundary

## Objective

Resolve whether the `AppleiSubEngine` interface carried by AppleOnboardAudio is a missing source dependency for the Snow Leopard PowerPC base system, without fabricating an implementation or silently treating a proprietary runtime component as open source.

## Published-source evidence

Apple's published `AppleOnboardAudio-258.3.1` tree contains `AppleiSubEngine.h`, but no `AppleiSubEngine.cpp` implementation or build target for the service. The active PowerPC tree preserves that exact interface boundary.

The recovered `AppleUSBAudio-273.4.1` Snow donor likewise contains no `AppleiSubEngine` implementation or personality. That project therefore does not close the service merely because iSub is a USB-audio device.

Indexed Apple OSS mirrors and historical source copies return the same interface header without an implementation source. The historical CoreAudio API archive at commit `921a8219f7d8524a7ee217713a76e83ab9f30339` preserves an October 2001 discussion in which Apple Applications Engineering describes iSub as a special USB-audio path that receives filtered bass rather than behaving like a normal USB audio output. This supports the already-published split between the normal AppleUSBAudio engine/device path and the separate iSub service; it is behavioral/interface evidence, not redistributable implementation source.

## Consumer behavior

`Apple02DBDMAAudioDMAEngine` does not link an iSub provider. It registers a `gIOPublishNotification` match for `"AppleiSubEngine"`, attaches only if such a service appears, and otherwise continues operating without it. Start/stop/buffer synchronization calls are guarded by the optional provider state.

Therefore the missing implementation is not a required compile/link dependency of the accepted AppleOnboardAudio base targets.

## Classification

`AppleiSubEngine` is classified as an **optional unavailable/proprietary runtime provider boundary**, not an unresolved source dependency of the PowerPC base system.

This classification does not reconstruct iSub, promote a replacement KEXT, or claim iSub hardware support. A future independently licensed implementation could be assessed separately against the published header and hardware behavior, but the base source graph does not wait on it.

## Validation boundary

This record establishes source-graph classification only. It does not claim a native build, KEXT load, USB transaction, audio filtering, iSub synchronization, volume/mute behavior, sleep/wake behavior, or hardware validation.
