# AppleOnboardAudio-258.3.1: Screamer and Burgundy PPC32 codec targets

## Incremental identity

This reconciliation starts from PowerPC commit `ff238e461ab7e00ddb34c19360e7c30457845da3`, active audio tree `3c249de2277f500f8d960a9a6fc1fcfeff4b1469`, after the accepted modern/legacy DBDMA, I2S control, device-tree updater and Dallas slices.

The resulting active tree is `396e0c65be580c4ca738b9cf1b6c638ebfd806b5`. The immutable Leopard donor remains upstream commit `46f2f8a643cc36e1332feece6e39dd42a37302ab`, donor tree `88fd23eb2748bfbdd0899d62fc01358f627c56a7`.

All implementation source remains donor-identical. The incremental project delta adds `VALID_ARCHS = ppc` to four AppleScreamerAudio and four AppleBurgundyAudio configurations.

## Accepted targets

`AppleScreamerAudio` and `AppleBurgundyAudio` are each one-source KEXT targets with zero PBX target dependencies. Their source files are `AppleScreamerAudio.cpp` and `AppleBurgundyAudio.cpp` respectively.

Both subclass `Apple02Audio`. Their bundle metadata declares `com.apple.driver.Apple02Audio` and `com.apple.driver.Apple02DBDMAAudio` dependencies. The legacy DBDMA target is now represented and accepted for PPC32; the `Apple02Audio` superclass/runtime provider remains unaccepted.

Debug, Debug_KPrintf, Release and Default for both codec targets now explicitly set `VALID_ARCHS = ppc`.

## Snow source/API continuity

Both codecs use the provider's device-memory map for the DBDMA/audio register aperture and locate the `sound` device-tree node through `childFromPath`. Active Snow XNU retains `IOService::mapDeviceMemoryWithIndex` and `IORegistryEntry::childFromPath`.

Screamer performs direct codec/sound/frame register accesses with `OSReadLittleInt32` and `OSWriteLittleInt32` and uses `IOSleep` for codec settling/recalibration delays. Burgundy uses the same explicit little-endian register accessors and `IODelay` for status sequencing. Snow retains the delay interfaces used by both.

The inherited methods invoked by `super::` are declared by the exact in-tree `Apple02Audio` interface/source. That source relationship establishes source-level compatibility for the subclass implementations but does not accept or validate the Apple02Audio KEXT itself.

## PPC32 and runtime boundary

These are accepted as `ppc`/PPC32 KEXT targets. No PPC64 compatibility is inferred for these legacy PowerMac codec register paths.

Because each bundle requires `com.apple.driver.Apple02Audio`, neither target is claimed runnable until the Apple02Audio provider itself is reconciled and accepted.

## Acceptance boundary

No compilation, linking, KEXT loading, Apple02Audio provider attachment, codec register access, audio I/O, DMA execution, sleep/wake exercise or hardware validation is performed on PowerPC-Darwin.org.

Incremental delta: `patches/AppleOnboardAudio-258.3.1-screamer-burgundy-ppc32.patch`.
Manifest: `patches/AppleOnboardAudio-258.3.1-screamer-burgundy-ppc32.json`.

## Subsequent target-level project updates

The Screamer/Burgundy acceptance tree `396e0c65be580c4ca738b9cf1b6c638ebfd806b5` is a historical PPC32 checkpoint. Later codec/provider-target project metadata may advance the aggregate AppleOnboardAudio tree; the regression preserves this acceptance hash in its manifest, reconstructs the stored incremental patch from prior accepted targets, and requires the accepted codec PPC settings plus donor-identical implementation in the current tree.
