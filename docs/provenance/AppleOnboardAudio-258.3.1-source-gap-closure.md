# AppleOnboardAudio-258.3.1 published-source gap closure

## Scope

This increment closes two concrete defects in Apple's published `AppleOnboardAudio-258.3.1` source that are relevant to the accepted PowerPC working tree. It does not activate a replacement codec plug-in and does not make a compile, link or hardware claim.

The canonical base is `c48410613f934f8ec2b8978d1c5012613afd12ad`.

## Pinned external evidence

PowerDarwin commit `3b611607d1e5c73b8edfa289408c987d635691af` independently records both defects as D90 and D93 and carries narrowly scoped corrections:

- D90: `patches/AppleOnboardAudio-258.3.1/0001-declare-onyx-codec-and-codec-count.patch`;
- D93: `patches/AppleOnboardAudio-258.3.1/0002-define-convertnanostopercent.patch`.

Those deltas are applied here only after direct reconciliation against this repository's exact Apple 258.3.1 donor and active working source.

## D90: missing codec enum members

Apple's published `HardwarePluginType` stops at `kCodec_CS8416`, but the same source sizes I2C state arrays with `kCodec_NumberOfTypes` and bounds-checks codec references against that missing sentinel. The platform source also publishes PCM3052 I2C addresses, while Apple's Onyx target is the PCM3052 plug-in.

The active enum now appends `kCodec_PCM3052` and `kCodec_NumberOfTypes`. Existing codec numeric values are unchanged.

## D93: missing CPU-profiling helper

`AppleDBDMAFloatLib.h` declares `convertNanosToPercent(UInt64, UInt64, float *)`. `AppleDBDMAAudio.cpp` calls it when calculating current and average output processing CPU usage. No definition exists in Apple's published 258.3.1 implementation.

The active `AppleDBDMAClip.c` now defines the helper. The implementation converts the 64-bit counters to `double` in two 32-bit halves, avoiding reliance on an external integer-to-floating helper in the KEXT path, computes the percentage, and returns `0.0f` for a zero denominator.

## Onyx follow-on boundary

The investigation that exposed D90/D93 also found a pinned open implementation for the otherwise stub-only Apple Onyx codec target: PowerDarwin's MIT/BSD-2-Clause `replacements/OpenOnyx/` at the same donor commit. Its interface is materially compatible with Apple's `AudioHardwareObjectInterface` and PCM3052 platform path, but it is not promoted by this increment. It remains a separate donor candidate requiring its own source/API/personality and Snow build-policy acceptance.

`AppleToonieAudio` remains unresolved.


## Historical regression-scope correction

The earlier DBDMA, I2SControl, device-tree-updater, TAS/Topaz, Dallas, Apple02DBDMA, Screamer/Burgundy, DACA/Texas, AOAHALPlugin, Apple02Audio-provider and modern-provider acceptance tests originally asserted that the **current** AppleOnboardAudio component tree could differ from the pristine donor only in the Xcode project. That accidentally promoted a point-in-time acceptance condition into a permanent global immutability rule.

Those eleven audits now retain their donor/project checks while explicitly allowing only the two separately provenance-locked implementation repairs from this increment: `AppleOnboardAudio/AppleOnboardAudioUserClient.h` and `AppleOnboardAudio/AppleDBDMAClip.c`. All other implementation sources remain byte-identity checked against the donor, and `test_apple_onboard_audio_source_gap_closure.py` independently locks the content and evidence for the two allowed repairs.

This form works in the repository's shallow GitHub Actions checkout and keeps future source mutations review-visible: any additional implementation change must be deliberately added to the audited delta set with its own provenance.

## Validation boundary

This is source/API/link-closure evidence plus regression locking only. No PowerPC compile/link, KEXT load, provider match, I2C codec transaction, audio I/O, sleep/wake or hardware result is claimed.

The patch record uses standard unified-diff hunk ranges and is replayed with `git apply --check` against the pristine `src/releases/10.5.8/AppleOnboardAudio-258.3.1` donor by the regression guard.

Patch: `patches/AppleOnboardAudio-258.3.1-source-gap-closure.patch`  
Manifest: `patches/AppleOnboardAudio-258.3.1-source-gap-closure.json`  
Regression: `tests/test_apple_onboard_audio_source_gap_closure.py`
