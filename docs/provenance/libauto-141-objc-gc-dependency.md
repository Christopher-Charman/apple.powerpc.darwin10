# libauto-141: recover Snow Leopard Objective-C GC dependency source

## Source identity

- Apple OSS project: `libauto`
- tag: `libauto-141`
- upstream commit: `f86a87f7b86eb55e963a2e0ec0a88a0e57339fd8`
- upstream tree: `af6613690cde12aba7da82927ba2c694045f5339`
- repository snapshot: `src/releases/10.6/libauto-141/`
- file count: 114 tracked blobs
- imported subtree identity: exactly `af6613690cde12aba7da82927ba2c694045f5339`

The source is an official Mac OS X 10.6 release member. Apple did not republish `libauto` in the 10.6.8 OSS manifest, so it is treated as a same-era runtime dependency source rather than silently relabelled as a 10.6.8 release member.

## Verified consumer

`DSTools-134` builds `DSObjCWrappers.framework` with `GCC_ENABLE_OBJC_GC = YES` in Development, Deployment and Default configurations. Leopard's predecessor explicitly allowed `ppc64` for those framework configurations; Snow Leopard still declares PPC64 valid but the Development architecture list omits it.

That framework therefore creates a concrete Objective-C garbage-collection runtime dependency. Recovering `libauto-141` is dependency closure for that source path, not generic historical-source accumulation.

## PowerPC64 source evidence

The recovered GC runtime already contains explicit PowerPC64 implementation paths, including:

- `AutoConfiguration.h`: separate `__ppc64__`/LP64 configuration branches;
- `AutoDefs.h`: PPC64 atomic compare/exchange and architecture definitions;
- `AutoThread.cpp`: distinct PPC32 and PPC64 thread-state handling;
- `auto_impl_utilities.c`: separate PPC32/PPC64 architecture code;
- pointer arithmetic uses `uintptr_t` / `intptr_t` throughout the reviewed GC data structures.

No PowerPC patch is applied to this pristine dependency snapshot by this admission. The separate question of promoting a modified working copy is decided only if a concrete source defect is found.

## Scope

This change recovers official source and pins it in the source graph. It does not claim a built GC runtime, successful Objective-C GC linking, or hardware/runtime validation. No compilation is performed on PowerPC-Darwin.org.
