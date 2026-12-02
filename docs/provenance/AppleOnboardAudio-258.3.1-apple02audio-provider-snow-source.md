# AppleOnboardAudio-258.3.1: Apple02Audio PPC32 provider target

## Incremental identity

This provider reconciliation is based on canonical PowerPC commit `f61843ac2482d5eee288d946a160283fc00c9a30`, after AOAHALPlugin and the missing AppleHeathrow platform provider were accepted.

The baseline active AppleOnboardAudio tree is `d206c601e7c8726350d4914de8d0507115400470`; adding only four Apple02Audio `VALID_ARCHS = ppc` settings produces active tree `7d5f6e70ea877aacf897614a8fd664bcca8faf48`. The immutable Leopard donor remains commit `46f2f8a643cc36e1332feece6e39dd42a37302ab`, tree `88fd23eb2748bfbdd0899d62fc01358f627c56a7`.

All implementation C/C++/assembly/header blobs remain donor-identical. Only `AppleOnboardAudio.xcodeproj/project.pbxproj` differs.

## Apple02Audio target graph

The Apple02Audio PBX target is `089C1673FE841209C02AAC07`. Its source phase `089C1676FE841209C02AAC07` compiles exactly seven donor sources:

- `AppleLegacyAudio/Apple02Audio.cpp`;
- `AppleLegacyAudio/AudioDeviceTreeParser.cpp`;
- `AppleLegacyAudio/AudioHardwareDetect.cpp`;
- `AppleLegacyAudio/AudioHardwareOutput.cpp`;
- `AppleLegacyAudio/AudioHardwareInput.cpp` (displayed by the PBX project as AppleHardwareInput.cpp);
- `AppleLegacyAudio/AudioHardwareMux.cpp`;
- `AppleLegacyAudio/AudioHardwarePower.cpp`.

The target has seven explicit PBX dependencies: Apple02DBDMAAudio, AppleBurgundyAudio, AppleDACAAudio, AppleScreamerAudio, AppleTexasAudio, AppleTexas2Audio and AOAHALPlugin. Each kernel-side dependency has already been accepted for PPC32; AOAHALPlugin is accepted as a PPC Snow-SDK-bound bundle with CoreAudio retained as an external SDK/framework ABI boundary.

## Embedded KEXT dependency contract

The Apple02Audio target embeds its Info.plist in `productSettingsXML`. Its `OSBundleLibraries` dictionary contains exactly:

- `com.apple.driver.Apple02DBDMAAudio`;
- `com.apple.iokit.IOAudioFamily`;
- `com.apple.iokit.IOUSBFamily`;
- `com.apple.kernel.iokit`;
- `com.apple.kernel.libkern`;
- `com.apple.kernel.mach`.

The active source graph represents these through Apple02DBDMAAudio in the same audio tree, `IOAudioFamily-183.4.2`, `IOUSBFamily-424.4.1`, and Snow XNU `xnu-1504.15.3`. The earlier draft claims of IONDRVSupport, IOGraphicsFamily, IOUSBUserClient and IOPCIFamily bundle dependencies were not present in this target and are not retained.

## Platform-function closure

`AudioHardwarePower.cpp` waits for KeyLargo on relevant machines and calls `keyLargo_writeRegUInt8`; active `AppleKeyLargo-172.3.1` implements that selector.

Older mux/power paths wait for Heathrow and call `heathrow_safeReadRegUInt8`, `heathrow_writeRegUInt8`, and `heathrow_safeWriteRegUInt32`. Those exact selectors are now provided by the identity-preserving `AppleHeathrow-122.0.3` working source.

The seven compiled provider sources contain no ApplePMU/CUDA service matching or command/interrupt path. The separate unresolved ApplePMU dependency elsewhere in the reconstruction therefore does not block this target.

## Provider and HAL relationship

`Apple02Audio` subclasses Snow `IOAudioDevice` and sets `kIOAudioEngineCoreAudioPlugInKey` to `IOAudioFamily.kext/Contents/PlugIns/AOAHALPlugin.bundle`. This is now a represented PBX dependency. AOAHALPlugin's CoreAudio header/framework remains an explicit Snow SDK boundary rather than fabricated OSS source closure.

Optional AppleiSubEngine support remains an interface-level boundary; this provider acceptance does not independently accept an iSub runtime implementation.

## Acceptance boundary

This establishes PPC32 source/build-policy and represented dependency-graph acceptance for Apple02Audio. It does not validate compilation, linkage, KEXT loading, provider matching, device-tree changes, KeyLargo/Heathrow MMIO, DMA, codec operation, CoreAudio HAL interaction, audio I/O, power transitions or hardware compatibility.

No compilation, linking, KEXT loading, provider matching, register access, audio I/O, DMA execution, sleep/wake exercise or hardware validation is performed on PowerPC-Darwin.org.

Incremental delta: `patches/AppleOnboardAudio-258.3.1-apple02audio-provider-ppc32.patch`.
Manifest: `patches/AppleOnboardAudio-258.3.1-apple02audio-provider-ppc32.json`.
Regression: `tests/test_apple_onboard_audio_apple02audio_provider_snow_source.py`.


## Subsequent target-level project updates

The aggregate AppleOnboardAudio working-tree hash can advance after this provider acceptance as additional targets in the same Xcode project are reconciled. The Apple02Audio manifest therefore retains `7d5f6e70ea877aacf897614a8fd664bcca8faf48` as its historical acceptance tree while the regression continues to require donor-identical implementation blobs, the exact provider source/dependency graph, and Apple02Audio's accepted PPC32 build settings in the current active tree.
