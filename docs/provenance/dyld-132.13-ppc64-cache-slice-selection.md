# dyld-132.13: complete PPC64 shared-cache slice selection

Target: Apple's Snow Leopard 10.6.8 `dyld-132.13`, tag commit `aa1d7f7a6fb257f393648940bfc32c06fa886458`, pristine release tree `24bbd98dada6742b194fbf0b9f236ce93e80ee69` ([official Apple source](https://github.com/apple-oss-distributions/dyld/tree/dyld-132.13)). The working source is under `src/powerpc/dyld-132.13/`; the release tree remains untouched. License: Apple Public Source License 2.0, retained in the source header and `APPLE_LICENSE`.

PPC-compatible reference: Apple's Leopard `dyld-97.1`, commit `038de1519d13a9bd83d8580aa41d84031a754a04` ([official Apple source](https://github.com/apple-oss-distributions/dyld/tree/dyld-97.1)). It directly instantiates PPC64 Mach-O layouts from fat slices. Snow introduces `ArchPair` filtering and `getSlice()` selection, so the donor cannot be copied verbatim.

## Failure path

The earlier PPC64 cache restoration reinstated the `ppc64` Mach-O layout type and its fat/thin constructors, `-arch ppc64`, and the PPC64 cache backend. Three Snow-specific selection switches in `launch-cache/MachOLayout.hpp` still omit `CPU_TYPE_POWERPC64`:

1. `bestSliceForArch()` receives a PPC64 `ArchPair` for a filtered fat file and throws `unknown architecture`, before the restored PPC64 constructor is reached.
2. `compatibleSubtype()` rejects a filtered thin PPC64 file even when its CPU type equals the selected PPC64 architecture.
3. `getSlice()` cannot return an instantiated PPC64 layout for a cache root, dependent dylib, or `/usr/lib/dyld`; it throws `no compatible slice found`.

`ArchGraph::addRoot()`, `ArchGraph::getNode()`, and cache generation call `getSlice()`, so these omissions block the restored PPC64 cache path. They are absent from the pristine Snow source because Snow intentionally removed the PPC64 cache backend; after that backend was restored, they became a live incomplete adaptation.

## Correction and scope

Add `CPU_TYPE_POWERPC64` beside `CPU_TYPE_POWERPC` in those three switches, using Snow's existing CPU-type matching policy for PPC, i386, and x86_64. PPC64 still uses the restored big-endian thin-file recognition and `MachOLayout<ppc64>` constructors. No other architecture selection or release snapshot changes.

The exact one-file source delta is `patches/dyld-132.13-ppc64-cache-slice-selection.patch`, pinned by the companion JSON manifest. `tests/test_dyld_ppc64_shared_cache.py` now checks all three function bodies and confirms the pristine 10.6.8 source lacks these cases. The new test failed in all three subtests on the pre-fix working blob `453e4b39457ab564638bdf224ae3d1017ca2241d` and passed after the correction.

Verification is source-only. No compilation, linking, shared-cache generation, installation, or PowerPC hardware run is claimed.
