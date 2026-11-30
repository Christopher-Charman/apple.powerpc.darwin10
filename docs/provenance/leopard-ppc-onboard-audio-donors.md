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

`AppleOnboardAudio-258.3.1` remains donor-only. The recovered tree contains both Snow-compatible IOAudio/IOI2C platform-function paths and legacy code that still references `PPCI2CInterface`, the older AppleI2C API superseded by Snow Leopard's `IOI2CFamily` controller stack. Promoting the whole audio tree unchanged would therefore blur an actual adaptation boundary. It requires per-target reconciliation of IOAudioFamily, IOI2CFamily, GPIO/platform-function and legacy-code paths before active-tree materialization.

No compilation, audio-device initialization, codec I²C transaction, GPIO write, DMA activation, KEXT loading or hardware validation is performed on PowerPC-Darwin.org.
