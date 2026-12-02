# AppleOnboardAudio-258.3.1: PowerPC AudioI2SControl working target

## Incremental source identity

This target reconciliation starts from the accepted AppleOnboardAudio active tree at PowerPC commit `27455f4adbd0caa67b5d95543e3992857765dfda`, tree `227dafa86672fd60bc026047b4dadc4689e791c4`.

The resulting active tree is `843351543f720c81c61f272783babc472328f53c`. The immutable Leopard donor remains `AppleOnboardAudio-258.3.1`, upstream commit `46f2f8a643cc36e1332feece6e39dd42a37302ab`, donor tree `88fd23eb2748bfbdd0899d62fc01358f627c56a7`.

All implementation C/C++/assembly/header blobs remain byte-identical to the donor. This increment changes only `AppleOnboardAudio.xcodeproj/project.pbxproj` and adds four `VALID_ARCHS = ppc` settings to the AudioI2SControl target.

## Accepted target

`AudioI2SControl` is a single-source KEXT target whose source phase contains only `AppleLegacyAudio/AudioI2SControl.cpp`. It has no PBX target dependencies.

Its Debug, Debug_KPrintf, Release and Default configurations now explicitly set `VALID_ARCHS = ppc`.

The source includes `Apple02Audio.h`, which is retained in the same materialized source tree as a compile-time header dependency. This does not accept the legacy Apple02Audio KEXT or its runtime stack.

## Active KeyLargo platform-function closure

`AudioI2SControl` waits for the `KeyLargo` service and calls three platform functions:

- `keyLargo_powerI2S`;
- `keyLargo_safeWriteRegUInt32`;
- `keyLargo_safeReadRegUInt32`.

The active `AppleKeyLargo-172.3.1` source registers and implements all three names in both the AppleKeyLargo and AppleK2 paths. Snow XNU `IOService` retains `serviceMatching`, `waitForService` and `callPlatformFunction` with the interfaces used by the donor.

The source also retains explicit little-endian I2S register access through `OSReadLittleInt32` and `OSWriteLittleInt32`.

## Acceptance boundary

This target-level promotion establishes editable PPC source/build-policy coverage for AudioI2SControl only. It does not accept Apple02Audio, the main AppleOnboardAudio provider, codec plug-ins, other legacy audio KEXTs, or the remaining I2C/GPIO/I2S transport/platform targets.

No compilation, linking, KEXT loading, I2S clock/register access, audio I/O, provider attachment, sleep/wake exercise or hardware validation is performed on PowerPC-Darwin.org.

Incremental delta: `patches/AppleOnboardAudio-258.3.1-audio-i2s-control-ppc.patch`.
Manifest: `patches/AppleOnboardAudio-258.3.1-audio-i2s-control-ppc.json`.
Regression: `tests/test_apple_onboard_audio_i2s_control_snow_source.py`.

## Subsequent target-level project updates

The AudioI2SControl acceptance tree `843351543f720c81c61f272783babc472328f53c` is a historical target checkpoint. Later target-specific project metadata may advance the aggregate AppleOnboardAudio tree; the guard preserves this acceptance hash in the manifest, verifies the stored incremental patch against the reconstructed DBDMA baseline, and requires the accepted AudioI2SControl PPC settings in the current tree.
