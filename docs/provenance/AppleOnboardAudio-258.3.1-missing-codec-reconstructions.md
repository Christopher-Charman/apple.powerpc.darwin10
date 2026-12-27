# AppleOnboardAudio Onyx/Toonie reconstruction candidates

## Purpose

Apple's `AppleOnboardAudio-258.3.1` target graph packages `AppleOnyxAudio` and `AppleToonieAudio`, but the published source for both targets is include-only. The accepted modern provider therefore cannot cover every layout referenced by its own embedded personalities without a separately reconstructed plug-in.

This increment stages **non-active** candidates only. It does not replace Apple's stubs in `src/powerpc/`, modify the AppleOnboardAudio Xcode project, or claim a successful PowerPC build.

## Onyx: pinned open donor

PowerDarwin D94 at commit `3b611607d1e5c73b8edfa289408c987d635691af` contains a complete `OpenOnyx` plug-in for the PCM3052 codec. The six files under `historical/reconstructions/AppleOnboardAudio-258.3.1/OpenOnyx/` are exact copies of that pinned donor and retain its MIT and BSD-2-Clause notices.

D94 depends on the same D90/D93 source-gap closure staged separately in this repository. Its personality preserves the Apple provider contract relevant to selection: `PluginID=Onyx`, `IOMatchCategory=Onyx`, `LoadOnyx=YES`, `IOProviderClass=AppleOnboardAudio`, with the same 18-frame input and 20-frame output latency recorded by Apple's target. The implementation uses the PCM3052 I2C path that is made source-complete by the separate D90-style `kCodec_PCM3052` correction.

No PowerDarwin runtime claim is promoted into this repository's acceptance state. The donor is evidence and a build candidate until this repository's own native gate passes.

OpenOnyx is intentionally a **separate replacement KEXT**, not a binary or bundle-identity clone of Apple's empty `AppleOnyxAudio.kext`. Its bundle identifier is `io.github.nyg.driver.OpenOnyx`, executable `OpenOnyx`, and I/O Kit class `OpenOnyxAudio`; compatibility is provided through the same `PluginID=Onyx`, `IOMatchCategory=Onyx`, `LoadOnyx=YES`, and `IOProviderClass=AppleOnboardAudio` contract. A later promotion therefore needs an explicit aggregate-packaging change: stop copying the empty Apple plug-in and package/install OpenOnyx instead. Compile/link qualification alone does not authorize that packaging mutation.

## Toonie: independent ABI reconstruction

Apple's published target provides the canonical Toonie personality but no class body. A contemporary independent implementation exists in upstream Linux `v2.6.32`, `sound/aoa/codecs/toonie.c` (blob `f13827e17562959d178d92edd76db44e545b84bc`, GPL-2.0). That source is used only to establish hardware behavior; its implementation text is not copied.

The demonstrated hardware facts are unusually narrow: Toonie is an output-only DAC; it accepts 16- and 24-bit PCM at 32, 44.1, 48, 88.2 and 96 kHz; it has no codec register/control-bus programming; and its suspend/resume path has no codec-specific operation.

`historical/reconstructions/AppleOnboardAudio-258.3.1/AppleToonieAudio/` implements those facts against Apple's published `AudioHardwareObjectInterface`. In particular:

- `start()` retains and opens the AppleOnboardAudio provider with the same multi-open service lifecycle used by Apple's source-complete codec plug-ins, and closes that provider on termination;
- `preDMAEngineInit()` retains the plug-in only when the provider supplied a platform interface;
- `hasHardwareVolume()` returns false so the existing AppleOnboardAudio software-volume path is selected;
- sample rate and sample depth validation are explicit;
- power-state transitions carry no invented hardware transaction;
- plug-in state exposes no register cache;
- `getPluginType()` returns `kCodec_Unknown` because Apple's published `HardwarePluginType` has no Toonie enumerator. Matching remains through the canonical `PluginID=Toonie` personality rather than inventing a diagnostic ABI value.

The Linux transport factors (system clock 256fs, bus factor 64fs) are recorded in the manifest for later native/hardware validation but are not redundantly programmed in this codec plug-in because AppleOnboardAudio owns the I2S transport.

## Native qualification gate

`tools/native-aoa-missing-codecs-ppc-build.sh` is prepared for a Darwin 10 PowerPC/Xcode host. It performs compile/link and Mach-O architecture inspection only:

1. copies the accepted AppleOnboardAudio tree into an isolated work directory;
2. overlays only the reconstructed Toonie `.cpp/.h` into the existing Apple target and builds `AppleToonieAudio` as thin PPC;
3. builds the pinned OpenOnyx donor against the accepted AppleOnboardAudio headers;
4. records `file`, `lipo`, `otool`, undefined-symbol and checksum evidence;
5. does **not** load either KEXT.

A successful compile/link would qualify source/link closure only. Provider matching, codec traffic, audio I/O and power transitions remain later PowerPC hardware gates.

## Validation boundary

The current acceptance is provenance/source-contract only. Neither candidate is active in the canonical Apple source tree, and no compile, link, KEXT load or hardware result is claimed.

Manifest: `historical/reconstructions/AppleOnboardAudio-258.3.1/reconstruction-manifest.json`  
Regression: `tests/test_apple_onboard_audio_missing_codec_reconstructions.py`


## Regression qualification

On 27 December 2026 the missing-codec regression was extended to lock the
prepared native gate itself. The test now verifies the Darwin 10/PowerPC host
guard, required Xcode 3-era compiler/tool inspection, isolated thin-PPC
AppleToonieAudio and OpenOnyx build actions, evidence capture, and the
explicit no-load/no-hardware boundary.

The AppleOnboardAudio missing-codec regression passes **7/7** on the owned
`powerpc-live` Linux host with Python 3.6. This qualifies the gate and
candidate metadata only; neither codec candidate has a native compile/link,
KEXT-load, audio-I/O or hardware acceptance result.
