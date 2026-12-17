# AppleUSBAudio-273.4.1: recover the Snow Leopard USB-audio donor for PowerPC

## Classification

`AppleUSBAudio-273.4.1` is now an additional Snow dependency/donor component, not a new member of Apple's separate 326-project Mac OS X 10.6.8 OSS manifest.

The DarwinBuild history closes the release identity precisely:

- `10F569` / Mac OS X 10.6.4 explicitly selects `AppleUSBAudio = 273.4.1`;
- `10H574` / 10.6.5 inherits `10F569` and does not override AppleUSBAudio;
- `10J567` / 10.6.6 inherits `10H574` and does not override it;
- `10J869` / 10.6.7 inherits `10J567` and does not override it;
- `10K540` / 10.6.8 inherits `10J869` and does not override it.

Therefore the DarwinBuild-selected AppleUSBAudio source for 10.6.8 remains **273.4.1**. Apple's separate `source-releases/10.6.8.json` does not list the project, so this repository keeps the distinction between a Snow DarwinBuild donor and a first-party 10.6.8 OSS-manifest member.

## Immutable source identity

The donor is pinned to `nickdowell/AppleUSBAudio-273.4.1` commit `62fcb03e2c2ea5c5335b4b488d897d8f7a5ca020`. That repository has one source-import commit containing exactly 20 files. Its complete Git tree is `190af8ba12e60d5a9422ee90429ab4dccd707849`.

The immutable copy is `historical/donors/AppleUSBAudio-273.4.1/`; the active editable copy is `src/powerpc/AppleUSBAudio-273.4.1/`. Both trees are byte/mode-identical to the pinned donor at admission. The APSL 2.0 headers remain intact.

The project identifies itself as `com.apple.driver.AppleUSBAudio`, version `2.7.3f1`, and contains two native targets:

- `AppleUSBAudio (Kernel Extension)`;
- `AppleUSBAudioFloatLib`.

The float library is source-complete: it builds the published `AppleUSBAudioClip.cpp`; no prebuilt archive is imported.

## PowerPC source/build continuity

No architecture patch is required. The Apple Xcode project explicitly includes `ppc` in all four KEXT target configurations, all four `AppleUSBAudioFloatLib` configurations, and the four project configurations. The same project also retains Intel/64-bit selections; this promotion does not remove them from the immutable donor or invent a PowerPC-only source fork.

The source has no `__i386__` or `__x86_64__` implementation split. It retains explicit endian-aware code: `BigNum.h` handles `__BIG_ENDIAN__`, USB control values are converted to little endian where the protocol requires it, and the stream's advertised sample-byte order is deliberately little endian.

The KEXT's generic `OSBundleLibraries` contract requires IOAudioFamily and IOUSBFamily plus the kernel environment. The active Snow tree already contains later `IOAudioFamily-183.4.2` and `IOUSBFamily-424.4.1` source. More importantly, Apple kept `AppleUSBAudio-273.4.1` unchanged through the 10.6.8 DarwinBuild inheritance chain while those platform families advanced, which is direct Snow compatibility evidence.

## iSub boundary

This source does **not** contain an `AppleiSubEngine` implementation or personality. That resolves an earlier ambiguity: the interface header carried by AppleOnboardAudio is not evidence that 273.4.1 supplies the optional iSub service.

AppleOnboardAudio's DBDMA path discovers `AppleiSubEngine` dynamically and continues without it. iSub support therefore remains a separate optional provider boundary and is not required for base AppleUSBAudio or AppleOnboardAudio source promotion.

## Native PowerPC gate

`tools/native-appleusbaudio-273-ppc-build.sh` is prepared for a Darwin 10 PowerPC/Xcode host. It forces a thin `ppc` Deployment build of the KEXT, lets the target dependency build `AppleUSBAudioFloatLib`, and records `file`, `lipo`, `otool`, undefined-symbol and checksum evidence for both products.

The gate does not load the KEXT and does not perform a USB or audio transaction.

## Acceptance boundary

This promotion establishes exact source identity, Snow release lineage, PowerPC project eligibility and dependency/API continuity. It does not claim successful compilation, linking, KEXT loading, USB matching, isochronous streaming, clocking, audio I/O, power transitions or hardware operation.

Manifest: `patches/AppleUSBAudio-273.4.1-snow-donor.json`  
Regression: `tests/test_apple_usb_audio_273_snow_donor.py`  
Native gate: `tools/native-appleusbaudio-273-ppc-build.sh`
