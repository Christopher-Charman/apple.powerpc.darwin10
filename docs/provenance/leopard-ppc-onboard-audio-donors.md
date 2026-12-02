# Leopard PPC onboard-audio and I2S donor layer

This layer recovers two exact Mac OS X 10.5.8 PowerPC audio sources as immutable donors:

| Project | Apple tag | Commit | Exact tree | Blobs |
| --- | --- | --- | --- | ---: |
| AppleI2S | `AppleI2S-101.3.1` | `83ef7c9e83f99508661ccc40ebd89304b48f9e19` | `3cb032ae988ea423494ccb629b17bc710ead7fab` | 4 |
| AppleOnboardAudio | `AppleOnboardAudio-258.3.1` | `46f2f8a643cc36e1332feece6e39dd42a37302ab` | `88fd23eb2748bfbdd0899d62fc01358f627c56a7` | 202 |

Both imported repository subtrees match the listed Apple Git trees exactly. The large AppleOnboardAudio tree was materialized in bounded commits, but its final subtree identity is unchanged from Apple upstream.

## Hardware-layer relationship

These projects are grouped by machine function rather than by a claimed link-time dependency.

`AppleI2S` is the platform-facing I²S register service. It publishes an `AppleI2S` resource and implements register access through `callPlatformFunction` against KeyLargo/K2. Its source names the I²S control, serial-format, codec-message, frame and data-word registers within those system I/O controllers.

`AppleOnboardAudio` is the larger machine-specific audio stack. Its project contains IOAudioFamily plug-ins/KEXTs, DBDMA engines, I²S transport code, GPIO platform interfaces and an `AppleIOI2CAudioCodec` target that declares `IOI2CFamily` and `IOPlatformFunction` dependencies. Its platform-function implementations explicitly wait for `AppleKeyLargo` or `AppleK2`, discover I²S device-tree nodes, transact with codec services through IOI2C calls, and control codec/headphone/speaker GPIO functions.

This connects the audio donor layer to the already recovered KeyLargo/K2, GPIO and I²C platform sources and to the accepted Snow Leopard IOAudioFamily PPC/PPC64 restoration.

## Promotion state and scope boundary

`AppleI2S-101.3.1` has now been promoted unchanged into `src/powerpc/` after direct reconciliation with Snow Leopard's `IOService`, `AppleMacIODevice`, device-tree and `callPlatformFunction` contracts. Its immutable donor remains the comparison baseline; see `docs/provenance/AppleI2S-101.3.1-snow-source.md`.

`AppleOnboardAudio-258.3.1` is now materialized under `src/powerpc/` with target-specific acceptance. The modern `AppleDBDMAAudio` KEXT and its already-PPC `AppleDBDMAAudioLib` dependency are reconciled against Snow `IOAudioFamily-183.4.2` and XNU DBDMA. `AudioI2SControl`, `AudioDeviceTreeUpdater`, and `AppleDallasDriver` are accepted as bounded PowerPC targets after their KeyLargo, registry/device-tree and GPIO/timing interfaces were reconciled. The legacy `Apple02DBDMAAudio` engine and its private `Apple02DBDMAAudioFloatLib` are accepted for PPC32. `AppleScreamerAudio` and `AppleBurgundyAudio` are accepted as donor-identical PPC32 codec targets, and `AppleDACAAudio`, `AppleTexasAudio`, and `AppleTexas2Audio` are now also accepted as PPC32 codec targets after their AudioI2SControl PBX dependency, PPCI2C interface, KeyLargo I2S power path, Texas Dallas-service path, and Snow KUNC notification API were reconciled. `Apple02Audio` is now accepted as the PPC32 superclass/runtime provider after its actual source phase, seven PBX dependencies, embedded Apple02DBDMAAudio/IOAudioFamily/IOUSBFamily/XNU bundle contract, KeyLargo path and restored AppleHeathrow selectors were reconciled. `AOAHALPlugin`, the final explicit Apple02Audio PBX dependency, is now accepted as a PPC Snow-SDK-bound user-space bundle: its one-source implementation is donor-identical and architecture-neutral, CoreFoundation/IOKit user interfaces are represented by Snow OSS sources, and the unavailable CoreAudio public SDK headers/framework ABI remain an explicit external SDK boundary rather than fabricated source closure. Optional `AppleiSubEngine` support also remains outside source-graph acceptance because only its interface header is represented. The source-complete modern-provider plug-ins `AppleTAS3004Audio` and `AppleTopazAudio` are accepted as PPC32 source/build targets after their AppleOnboardAudio/IOAudio/kernel bundle contract and Snow registry interfaces were reconciled. The modern `AppleOnboardAudio` provider implementation/build policy is now accepted for PPC32 after its 30-file source phase, AppleMacIODevice/IOAudioDevice superclass contracts, AppleDBDMAAudio/IOAudio/IOUSB/XNU runtime libraries, KeyLargo/K2, AppleI2S, AppleI2C/PPCI2C and IOI2C platform paths, and explicit mapped-register endianness were reconciled; all implementation blobs remain donor-identical. `AppleOnyxAudio` and `AppleToonieAudio` remain unresolved source/binary boundaries because Apple's published target sources are include-only stubs with no class implementation found in the inspected published AppleOnboardAudio tags; `AppleIOI2CAudioCodec` remains a codeless IOI2C personality. Because those unresolved targets are still packaged by the provider project and referenced by some hardware-layout PluginID/HardwareObjects data, full aggregate package/runtime hardware coverage remains outside acceptance. Its references to `PPCI2CInterface` are not obsolete: Snow IOGraphics, AppleHWSensor and IOI2C user code retain that compatibility interface, and the exact AppleI2C companion provider is materialized under `src/powerpc/`. See the target-specific AppleOnboardAudio provenance records under `docs/provenance/`.

No compilation, audio-device initialization, codec I²C transaction, GPIO write, DMA activation, KEXT loading or hardware validation is performed on PowerPC-Darwin.org.
