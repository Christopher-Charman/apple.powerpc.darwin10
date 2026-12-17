# AppleOnboardAudio-258.3.1: modern provider PPC32 implementation/build-policy acceptance

## Incremental identity

This reconciliation starts from canonical PowerPC commit `b38592afba786464e1272206b094f10229f83ba5`, where TAS3004/Topaz are accepted and the active AppleOnboardAudio tree is `5d4b3adc66f51e1f36cf311acd3262fbe3cea1e0`.

Adding only four `VALID_ARCHS = ppc` settings to the modern AppleOnboardAudio KEXT configurations produces acceptance tree `4d23fbded7f7632c92d0a0a943e2e62a8dbf3208`. The immutable Leopard donor remains AppleOnboardAudio-258.3.1, upstream commit `46f2f8a643cc36e1332feece6e39dd42a37302ab`, donor tree `88fd23eb2748bfbdd0899d62fc01358f627c56a7`.

All C/C++/header/assembly implementation blobs remain donor-identical. Only the shared Xcode project changes.

## Provider implementation

The modern `AppleOnboardAudio` target matches `IOProviderClass = AppleMacIODevice` and `IONameMatch = AOAbase`, and subclasses Snow `IOAudioDevice`. Its source phase contains 30 donor source files covering the provider, user client, hardware-object interface, transport factories, I²S transports, and DBDMA/FCR/GPIO/I²C/I²S platform interfaces.

The provider source phase contains no x86/PPC conditional implementation fork and no direct ApplePMU/CUDA service or command dependency. Its four Debug, Debug_KPrintf, Release and Default configurations now explicitly set `VALID_ARCHS = ppc`.

## Represented core runtime contracts

The provider's embedded KEXT dependency contract requires:

- `com.apple.driver.AppleDBDMAAudio`;
- `com.apple.iokit.IOAudioFamily`;
- `com.apple.iokit.IOUSBFamily`;
- `com.apple.kernel.iokit`;
- `com.apple.kernel.libkern`;
- `com.apple.kernel.mach`.

These are represented by the accepted AppleDBDMAAudio target, `IOAudioFamily-183.4.2`, `IOUSBFamily-424.4.1`, and Snow XNU.

The platform-interface source also closes against active PowerPC platform source:

- KeyLargo/K2 provides `keyLargo_powerI2S`;
- AppleI2S publishes the `AppleI2S` resource and provides its register platform functions;
- IOI2CFamily provides `IOI2CReadI2CBus`, `IOI2CWriteI2CBus`, `IOI2CClientRead`, and `IOI2CClientWrite`;
- AppleI2C provides the legacy `PPCI2CInterface.i2c-mac-io` compatibility provider;
- mapped FCR/I²S register paths use explicit `OSReadLittleInt32`/`OSWriteLittleInt32` access, preserving PowerPC host/device endian conversion.

## Packaged plug-in boundary

The Xcode provider target has seven PBX dependencies and copy phases that package plug-in KEXTs. Four executable dependencies are already source-accepted: AppleDBDMAAudio, AppleTAS3004Audio, AppleTopazAudio, and AOAHALPlugin. `AppleIOI2CAudioCodec` is a codeless IOI2C personality.

`AppleOnyxAudio` and `AppleToonieAudio` remain unresolved. Apple's published targets contain include-only `.cpp`/`.h` stubs with no corresponding class implementation found in the inspected AppleOnboardAudio release history or indexed public source. The provider personality includes layouts whose `PluginID`/`HardwareObjects` values reference Onyx and Toonie, so those hardware layouts are not claimed runnable from the recovered OSS source.

The 30 provider implementation sources do not reference the Onyx/Toonie class names directly. Their absence is therefore a packaged plug-in/hardware-layout coverage boundary rather than an unresolved symbol in the provider implementation itself.

## Acceptance statement

This increment accepts the modern AppleOnboardAudio **provider implementation and PPC32 build policy**. It does not claim full PBX aggregate/package closure or complete runtime hardware coverage. Layouts requiring the unresolved Onyx/Toonie plug-ins remain outside acceptance, while source-complete provider/TAS/Topaz paths can continue through later build and hardware validation.

## Validation boundary

No compilation, linking, KEXT loading, provider matching, MMIO, DBDMA execution, I²C/I²S transaction, audio I/O, power transition or hardware validation is performed on PowerPC-Darwin.org.

Incremental delta: `patches/AppleOnboardAudio-258.3.1-modern-provider-ppc32.patch`.
Manifest: `patches/AppleOnboardAudio-258.3.1-modern-provider-ppc32.json`.
Regression: `tests/test_apple_onboard_audio_modern_provider_snow_source.py`.


## Follow-on reconstruction status — 17 December 2026

The unresolved-boundary statement above records the state at this provider acceptance point and is retained as historical evidence. Subsequent source work closed two defects in Apple's published 258.3.1 tree (the missing PCM3052/codec-count enum members and the missing `convertNanosToPercent` definition) and then identified PowerDarwin D94's permissively licensed `OpenOnyx` replacement plus upstream Linux v2.6.32 Toonie hardware-behavior evidence.

Non-active candidates are now staged under `historical/reconstructions/AppleOnboardAudio-258.3.1/`. `OpenOnyx` is an exact pinned donor with its own bundle/class identity and therefore requires an explicit later packaging change; the Toonie candidate is independently authored against Apple's published plug-in ABI and does not copy GPL implementation text. Neither candidate is promoted into `src/powerpc/`, and no compile, link, KEXT-load, audio-I/O or hardware claim is added by this follow-on.
