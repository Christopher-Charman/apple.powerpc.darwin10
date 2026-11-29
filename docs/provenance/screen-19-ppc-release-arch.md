# screen-19: restore PowerPC architecture selection

Target: Apple's exact `screen-19` source in the 10.6.8 release inventory, upstream tag commit `6f5ae52fa1edab6f0af6b9dd1df79f27121714ce`, source tree `2dd45599d05549e3080f44113074e4c3a64f57d0`. Before this batch the tracked PowerPC working tree exactly matched the pristine 10.6.8 snapshot.

The Xcode project retains 1 explicit `ARCHS_STANDARD_32_64_BIT` selector. In the Snow Leopard/Xcode 3.2 build generation that standard selector is the Intel 32/64 set and excludes the PPC32 userland target.

Correction: replace that selector with `ARCHS = ppc` in the tracked working source. The pristine release snapshot remains unchanged. Exact delta: `patches/screen-19-ppc-release-arch.patch`; manifest: `patches/screen-19-ppc-release-arch.json`.

`tests/test_screen_19_ppc_release_arch.py` verifies the exact release-to-working delta, patch bytes, selector count and pinned upstream identity. This is source-only validation; no compilation or linking occurs on PowerPC-Darwin.org.
