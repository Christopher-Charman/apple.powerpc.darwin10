# IOGraphics-392.1: restore the PowerPC Open Firmware boot-NDRV fallback

## Target and lineage

The target is Apple's exact Snow Leopard 10.6.8 `IOGraphics-392.1` snapshot, upstream commit `2e341c2cee640a8a684c3593035193b17ddbbbb1`, pristine tree `ed07eb1e310d0f0a2ac01946619e0590e37ce60d`.

The relevant predecessor is Apple's initial Snow Leopard `IOGraphics-330`, commit `3eb595d943a208df85ba39aea3589c3e2692e085`. That source retained the Leopard PowerPC boot-NDRV path: `IOBootNDRV::fromRegistryEntry()` could recover the Open Firmware `address`, `linebytes`, `width`, `height`, and `depth` properties directly, while rejecting `display-type == "NONE"`. It also had a PowerPC `AAPL,boot-display` console fallback.

By 10.6.8, `IOBootNDRV` had been converted from a raw `fAddress` to an `IOMemoryDescriptor *fVRAMDesc`. Its constructor path became dependent on the console physical address being contained in an `IOService` device-memory range. If no such range describes an Open Firmware framebuffer, construction fails and `IONDRVFramebuffer::findVRAM()` has no boot descriptor to return.

## Restoration

Keep the 10.6.8 device-memory/subrange path unchanged and first. On 32-bit PowerPC only, if that path fails, recover the same five Open Firmware properties used by IOGraphics-330 and reject the same `display-type == "NONE"` case.

Instead of restoring the obsolete raw-address member, materialize the recovered physical framebuffer through:

`IODeviceMemory::withRange(address, rowBytes * height)`

This is a 10.6.8-native descriptor path: the same `IOGraphics-392.1` tree's `IOBootFramebuffer::getApertureRange()` uses `IODeviceMemory::withRange(bootDisplay.v_baseAddr, bytes)` for boot video, and Darwin 10's `IODeviceMemory::withRange()` delegates to `IOMemoryDescriptor::withAddressRange(... kIOMemoryMapperNone ...)`.

The fallback therefore restores the PowerPC/Open Firmware discovery contract without reverting later IOGraphics memory-descriptor work, changing Intel behavior, or modifying the pristine release snapshot.

Exact delta: `patches/IOGraphics-392.1-ppc-boot-ndrv-of-fallback.patch`.

## Validation boundary

`tests/test_iographics_ppc_boot_ndrv_fallback.py` verifies the pristine file identity, exact source delta, PPC guard, historical Open Firmware property contract, preservation of the newer device-memory path, and use of the descriptor factory already present in 10.6.8 IOGraphics.

This is source-level restoration only. No compilation, kernel loading, graphics acceleration, logout, sleep/wake, or hardware validation is performed on PowerPC-Darwin.org.
