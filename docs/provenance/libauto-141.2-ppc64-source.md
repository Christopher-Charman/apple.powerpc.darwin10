# libauto-141.2: PPC64 Snow LibSystem/GC source closure

## Scope

This is a follow-on architecture increment to the accepted PPC32 recovery of Apple's exact archived late-Snow `libauto-141.2` source. The immutable donor remains tree `67b88e8ab6dbdf598a68347e6c7d43d46f1aa3f8`; the earlier PPC32 acceptance point remains tree `67e0ce4271b18296433a1488267d64e9478aad5f`.

The final source-level PPC32+PPC64 working tree is `75246298197b90146f0e93db3bcc01c71b6f0e5d`. It still differs from the exact donor in only one file: `auto.xcodeproj/project.pbxproj`.

## Why PPC64 is source-supported

The 141.2 implementation does not merely compile generic 64-bit code. It contains explicit PowerPC64 paths:

- `AutoConfiguration.h` places `__ppc64__` on the 64-bit arena/pointer/allocation geometry with `__x86_64__`.
- `AutoDefs.h` supplies PowerPC64 `cntlzd` and 64-bit `ldarx` / `cmpd` / `stdcx.` synchronization paths.
- `AutoThread.cpp` selects `ppc_thread_state64_t`, `PPC_THREAD_STATE64_COUNT`, `PPC_THREAD_STATE64` and the PowerPC r1 stack pointer.
- `auto_impl_utilities.c` supplies the explicit PowerPC64 `ld` stack-frame path.
- `AutoMemoryScanner.cpp` keeps the AltiVec scanner intentionally limited to 32-bit `__ppc__`; the normal scanner is pointer-size-aware and remains the PPC64 path.

This is independently consistent with Apple's pinned `autozone-77.1` predecessor, whose Deployment project configuration explicitly lists `i386, ppc, ppc64, x86_64`.

## Snow target-graph correction

Snow 141.2 has four architecture lists relevant to the LibSystem product:

1. PBXProject Debug — `39B520070957B18600E999B7`;
2. PBXProject Release — `39B520080957B18600E999B7`;
3. `libauto.a` Debug — `B32408E70F142212006C44EB`;
4. `libauto.a` Release — `B32408E80F142212006C44EB`.

The compatibility-shim dylib has no target-local `ARCHS`, so it inherits the project list. The `LibSystem` aggregate depends on that shim plus `libauto.a`.

The cumulative active correction therefore retains `ppc` and adds `ppc64` to all four relevant lists. Restoring PPC64 only on `libauto.a` would leave the compatibility product filtered at project scope.

## Reproducibility

`patches/libauto-141.2-libsystem-ppc64.patch` is the cumulative exact-donor → current-working-tree patch. Its regression guard replays it with `git apply --check` against `historical/donors/libauto-141.2`.

The earlier PPC32 patch and manifest remain unchanged as historical acceptance-point evidence; the PPC64 manifest records the cumulative current state.

## Native qualification boundary

`tools/native-libauto-141.2-ppc64-build.sh` is prepared for a Darwin 10 PowerPC build host. It builds the Snow `LibSystem` aggregate with thin `ppc64` policy, locates `libauto.a` and the compatibility `libauto.dylib`, verifies their architecture with `lipo`, and records symbol/Mach-O evidence. It performs no GC runtime test.

This increment is source/build-policy closure only. It does not claim successful native compile/link, LibSystem integration, Objective-C garbage-collector execution, application compatibility, or G5 runtime validation.
