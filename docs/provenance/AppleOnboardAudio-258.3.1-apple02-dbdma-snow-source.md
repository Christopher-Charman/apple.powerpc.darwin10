# AppleOnboardAudio-258.3.1: legacy Apple02DBDMAAudio PPC32 targets

## Incremental identity

This reconciliation starts from PowerPC commit `571214abae69c70d475007f7c1ae456b28afa230`, active audio tree `a27aac0066897b6c97a3df271f6f53e705b3579d`.

The resulting active tree is `3c249de2277f500f8d960a9a6fc1fcfeff4b1469`. The immutable Leopard donor remains upstream commit `46f2f8a643cc36e1332feece6e39dd42a37302ab`, tree `88fd23eb2748bfbdd0899d62fc01358f627c56a7`.

All implementation source remains donor-identical. The incremental project delta adds `VALID_ARCHS = ppc` to four `Apple02DBDMAAudio` configurations and four `Apple02DBDMAAudioFloatLib` configurations.

## Accepted target pair

`Apple02DBDMAAudio` is an `IOAudioEngine` KEXT whose project dependency is only `Apple02DBDMAAudioFloatLib`. Its source phase contains `Apple02DBDMAAudioDMAEngine.cpp`.

`Apple02DBDMAAudioFloatLib` is a zero-dependency static library whose source phase contains `Apple02DBDMAAudioClip.c`. That source has explicit `__ppc__` assembly (`lwbrx`, `lhbrx`, `stwbrx`, `stfiwx`, `fctiw`, `rlwimi`) and extensive 32-bit `long` sample paths, making PPC32 the explicit accepted architecture.

## Snow API continuity

Active Snow `IOAudioFamily-183.4.2` retains the `IOAudioEngine` contracts used by the legacy engine. Snow XNU retains the PowerPC DBDMA descriptors/register operations and the memory/event infrastructure used by the implementation, including `IOMemoryDescriptor`, `IOFilterInterruptEventSource`, work-loop/command-gate APIs, aligned allocation and DBDMA start/stop/reset/control functions.

## Runtime provider boundaries

The engine includes `Apple02Audio.h` and calls provider methods through the `Apple02Audio` runtime object. The `Apple02Audio` KEXT is not accepted by this increment.

The source also supports an optional USB iSub path. It registers a publish notification for an `AppleiSubEngine` service and only enters that path if such a service appears. This repository contains the `AppleiSubEngine` interface header but no implementation source. The optional iSub provider therefore remains outside source-graph acceptance and is not required for the base DBDMA target promotion.

## PPC32 boundary

The private clip library is explicitly PowerPC assembly and 32-bit `long` code. The engine also contains physical descriptor/pointer-size assumptions. This promotion is `ppc`/PPC32 only; PPC64 is not inferred.

## Acceptance boundary

No compilation, linking, KEXT loading, DMA execution, audio I/O, Apple02Audio provider attachment, iSub attachment, USB audio, sleep/wake exercise or hardware validation is performed on PowerPC-Darwin.org.

Incremental delta: `patches/AppleOnboardAudio-258.3.1-apple02-dbdma-ppc32.patch`.
Manifest: `patches/AppleOnboardAudio-258.3.1-apple02-dbdma-ppc32.json`.

## Subsequent target-level project updates

The legacy DBDMA acceptance tree `3c249de2277f500f8d960a9a6fc1fcfeff4b1469` is a historical PPC32 checkpoint. Later codec/provider-target project metadata may advance the aggregate AppleOnboardAudio tree; the regression preserves this acceptance hash in its manifest, reconstructs the stored incremental patch from prior accepted targets, and requires the legacy engine/float-library PPC settings plus donor-identical implementation in the current tree.
