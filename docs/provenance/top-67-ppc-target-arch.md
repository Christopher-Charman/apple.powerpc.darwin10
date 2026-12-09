# top-67: restore PowerPC architecture selection

Target: Apple's exact `top-67` source in the 10.6.8 release inventory, upstream tag commit `87f1e0d9aa8df7d713d8a8d22c4891d3865c9a20`, source tree `90da75875c3f9987fdf0247a9cf583830582ef35`. Before this batch the tracked PowerPC working tree exactly matched the pristine 10.6.8 snapshot.

The Xcode project retains 2 explicit `ARCHS_STANDARD_32_64_BIT` selectors. In the Snow Leopard/Xcode 3.2 build generation that standard selector is the Intel 32/64 set and excludes the PPC32 userland target.

Correction: replace those target Debug/Release selectors with `ARCHS = ppc` in the tracked working source. The pristine release snapshot remains unchanged. Exact delta: `patches/top-67-ppc-target-arch.patch`; manifest: `patches/top-67-ppc-target-arch.json`.

`tests/test_top_67_ppc_target_arch.py` verifies the exact release-to-working delta, patch bytes, selector count and pinned upstream identity. This is source-only validation; no compilation or linking occurs on PowerPC-Darwin.org.

## Independent cumulative acceptance — 9 December 2026

The merged #113 correction is now independently rebound to the complete current component state by [`top-67-ppc-source-audit.md`](top-67-ppc-source-audit.md). The active tree is `c0b1bef4912183f6734d6372ff974a9623a67189`; pristine 10.6.8 remains `90da75875c3f9987fdf0247a9cf583830582ef35`. Both contain 85 recursive entries and the sole differing leaf is `top.xcodeproj/project.pbxproj`, where the exact two project-level architecture selectors remain the #113 `ppc` restoration. The cumulative audit also records that the executable target itself retains `$(NATIVE_ARCH)`; no cross-host PPC claim is made. No additional top source mutation is introduced by this acceptance.
