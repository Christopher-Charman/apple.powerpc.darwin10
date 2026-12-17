# AppleOnboardAudio-258.3.1: TAS3004 and Topaz PowerPC32 provider plug-ins

## Incremental source identity

This reconciliation starts from canonical PowerPC commit `9c81e38d3590024af4f4d5ee5429b557ee7e9244`, where the legacy Apple02Audio provider is accepted and the active AppleOnboardAudio tree is `7d5f6e70ea877aacf897614a8fd664bcca8faf48`.

Adding only eight project build settings produces acceptance tree `5d4b3adc66f51e1f36cf311acd3262fbe3cea1e0`. The immutable Leopard donor remains AppleOnboardAudio-258.3.1, upstream commit `46f2f8a643cc36e1332feece6e39dd42a37302ab`, donor tree `88fd23eb2748bfbdd0899d62fc01358f627c56a7`.

All implementation C/C++/header/assembly blobs remain donor-identical. Only `AppleOnboardAudio.xcodeproj/project.pbxproj` changes.

## Accepted targets

### AppleTAS3004Audio

`AppleTAS3004Audio` is a one-source KEXT target. Its source phase contains only `AppleOnboardAudio/AppleTAS3004Audio.cpp`; it has zero PBX target dependencies. Its personality matches `IOProviderClass = AppleOnboardAudio` and its embedded KEXT contract requires:

- `com.apple.driver.AppleOnboardAudio`;
- `com.apple.iokit.IOAudioFamily`;
- `com.apple.kernel.iokit`;
- `com.apple.kernel.libkern`;
- `com.apple.kernel.mach`.

The Debug, Debug_KPrintf, Release and Default configurations now explicitly set `VALID_ARCHS = ppc`.

The source subclasses the in-tree `AudioHardwareObjectInterface`, uses the accepted `PlatformInterface`/AppleDBDMAAudio/provider contracts, and its direct Snow kernel-facing registry/event-source headers remain represented by active XNU. No architecture-specific source branch is present.

### AppleTopazAudio

`AppleTopazAudio` has zero PBX target dependencies. Its source phase contains the Topaz KEXT implementation plus the in-tree Topaz plug-in factory and CS8420/CS8406/CS8416 implementations:

- `AppleTopazAudio.cpp`;
- `AppleTopazPluginFactory.cpp`;
- `AppleTopazPlugin.cpp`;
- `AppleTopazPluginCS8420.cpp`;
- `AppleTopazPluginCS8406.cpp`;
- `AppleTopazPluginCS8416.cpp`.

Its personality also matches `IOProviderClass = AppleOnboardAudio`, with the same AppleOnboardAudio/IOAudioFamily/kernel bundle contract. Its four configurations now explicitly set `VALID_ARCHS = ppc`.

The source uses the same donor-local `AudioHardwareObjectInterface`, `PlatformInterface`, AppleDBDMAAudio and provider interfaces. The Topaz codec-specific implementations are in the published donor tree and contain no x86/PPC conditional source fork requiring adaptation.

## Provider closure

The runtime provider required by both plug-ins is the separate modern `AppleOnboardAudio` KEXT. That provider is materialized in the active tree but remains unaccepted pending its own dependency/platform reconciliation. `IOAudioFamily-183.4.2` and Snow XNU do provide the other external family/kernel contracts named by the plug-in bundle metadata.

This acceptance is therefore source/build and provider-bound rather than standalone: TAS3004 and Topaz are claimed as PPC32 plug-in targets, while runtime closure remains contingent on later acceptance of the modern AppleOnboardAudio provider.

## Explicit unresolved source boundaries

`AppleOnyxAudio` and `AppleToonieAudio` are not promoted by this increment. In Apple's published AppleOnboardAudio source, their target source phases point to `.cpp` files that contain only includes, while the matching headers likewise contain only includes; no `AppleOnyxAudio` or `AppleToonieAudio` class implementation is present in the inspected published AppleOnboardAudio tags. Indexed public GitHub code search also returned no class or method implementation for either name. Their personalities therefore remain unresolved source/binary boundaries rather than being treated as functional source targets.

`AppleIOI2CAudioCodec` is also not given an architecture slice here. It is a codeless personality target with an empty source phase and an IOI2CFamily/IOPlatformFunction runtime contract; adding `VALID_ARCHS` would not restore executable source.

## Acceptance boundary

This establishes source/API/build-policy acceptance for the source-complete TAS3004 and Topaz provider plug-ins only. It does not establish the missing Onyx/Toonie implementations, accept the codeless I2C personality as executable source, or by itself complete the modern AppleOnboardAudio provider.

No compilation, linking, KEXT loading, provider matching, I2C codec transaction, SPDIF operation, audio I/O, interrupt delivery, power transition or hardware validation is performed on PowerPC-Darwin.org.

Incremental delta: `patches/AppleOnboardAudio-258.3.1-tas-topaz-ppc32.patch`.
Manifest: `patches/AppleOnboardAudio-258.3.1-tas-topaz-ppc32.json`.
Regression: `tests/test_apple_onboard_audio_tas_topaz_snow_source.py`.


## Follow-on reconstruction status — 17 December 2026

The explicit Onyx/Toonie boundary above is retained because it was the demonstrated state when this TAS/Topaz increment was accepted. Later work found a pinned permissively licensed Onyx replacement in PowerDarwin D94 and independent Toonie hardware-behavior evidence in upstream Linux v2.6.32. Those inputs now support non-active reconstruction candidates under `historical/reconstructions/AppleOnboardAudio-258.3.1/`; they do not alter this historical TAS/Topaz acceptance or promote either missing Apple plug-in into the active tree.
