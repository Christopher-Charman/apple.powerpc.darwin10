# AppleMPIC-1.5.3: promote reviewed PowerPC interrupt-controller source

## Source identity

The active source at `src/powerpc/AppleMPIC-1.5.3/` is byte/mode-identical to the preserved Leopard donor:

- Apple tag: `AppleMPIC-1.5.3`
- upstream commit: `2bb5e8d7c30f9a7bc078df493eaa99c992c06a38`
- exact tree: `370a2e9ce18a1cc30458ea1120166a42e65e79b6`
- tracked blobs: 4
- source mutation during promotion: none

Unlike IOI2CFamily, AppleMPIC is not referenced by the Snow Leopard 10.6.8 OSS superproject. This promotion is therefore based on explicit source/KPI compatibility review, not direct 10.6.8 membership.

## Existing PowerPC build contract

The only AppleMPIC target already declares:

```
VALID_ARCHS = ppc;
OTHER_CFLAGS = "-D_BIG_ENDIAN";
KERNEL_MODULE = YES;
MODULE_IOKIT = YES;
```

The source includes explicit PowerPC register-order helpers and uses the PPC `eieio`, `lwbrx` and `stwbrx` paths. No architecture-selector edit is required.

## Snow Leopard KPI review

The source's required kernel/IOKit headers all remain present in XNU 1504.15.3:

- `IOKit/IOLib.h`;
- `IOKit/IOService.h`;
- `IOKit/IODeviceTreeSupport.h`;
- `IOKit/IODeviceMemory.h`;
- `IOKit/IOPlatformExpert.h`;
- `sys/kdebug.h`;
- `ppc/proc_reg.h`.

The overridden `IOInterruptController` methods remain present with compatible signatures. In particular, Snow Leopard defines `IOInterruptVectorNumber` as `long` for non-LP64 builds, so AppleMPIC's `long vectorNumber` overrides remain type-compatible with its PPC32 target.

The source's HyperTransport PCI paths are also represented by the Snow Leopard `IOPCIDevice` contract, including:

- `extendedFindPCICapability(UInt32, IOByteCount *)`;
- `configRead32(UInt8)`;
- `configWrite32(UInt8, UInt32)`.

`IOPlatformExpertDevice::registerInterruptController(OSSymbol *, IOInterruptController *)` remains present as well.

## Promotion boundary

This is source-level promotion, not build/runtime acceptance. No compilation has been performed; the review does not prove binary KPI linkage, interrupt routing on a specific PowerMac/G5, HyperTransport EOI behavior, sleep/wake restoration or SMP IPI operation.

The active source remains guarded by exact tree identity plus the Snow Leopard API signatures used to justify promotion.

No compilation, KEXT loading, interrupt-controller registration or hardware validation is performed on PowerPC-Darwin.org.
