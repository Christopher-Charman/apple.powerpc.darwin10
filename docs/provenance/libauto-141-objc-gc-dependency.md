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

The pristine dependency snapshot remains immutable. A later source-closure review found one concrete Snow build-policy defect and now promotes an editable working copy under `src/powerpc/libauto-141/`.

## Active PPC32 LibSystem restoration — 17 December 2026

Snow `libauto-141` remaps the garbage collector into LibSystem. Its `LibSystem` aggregate target depends on both the `compatibility shim dylib` and the new `libauto.a` static-library target. The new `libauto.a` target's Debug and Release configurations explicitly enumerate only `x86_64` and `i386`, even though the implementation still contains PPC32/PPC64 branches.

The PowerPC predecessor is independently pinned: Apple's `autozone-77.1.tar.gz` has SHA-256 `7c4bd3624b3d8fb02bffe8c8eafa2f6f6d43dc5a81885f552726cc0b11bcc1d4` in the PowerDarwin source inventory. A mirror of that exact-era project at `takuma104/iphone-macruby` commit `1e04cdbb5f9fd362558803c03d9c3815f9df8a9c` shows project Deployment `ARCHS = (i386, ppc, ppc64, x86_64)` and Default `ARCHS = (i386, ppc)`.

The active tree starts from exact `libauto-141` tree `af6613690cde12aba7da82927ba2c694045f5339` and changes only `auto.xcodeproj/project.pbxproj`. The `libauto.a` Debug and Release architecture lists now append `ppc`, producing active tree `46bec58da4fe340da48f16cd1e0e4a7acc72c883`.

This increment intentionally restores **PPC32 only**. The predecessor also demonstrates PPC64 and Snow retains PPC64 implementation code, but PPC64 build-system closure is kept as a separate review rather than inferred into this base-system correction.

The correction is recorded as a replayable patch at `patches/libauto-141-libsystem-ppc32.patch`; its regression guard applies `git apply --check` against the pristine Snow source. Native qualification is prepared by `tools/native-libauto-141-ppc-build.sh`, which builds the Snow `LibSystem` aggregate for thin PPC and inspects `libauto.a` plus the compatibility `libauto.dylib`.

## Scope

This change establishes source and build-policy closure for the PPC32 LibSystem/Objective-C GC dependency. It does not claim successful native compilation, linking into LibSystem, Objective-C GC runtime behavior, or hardware/runtime validation. No compilation is performed on PowerPC-Darwin.org.
