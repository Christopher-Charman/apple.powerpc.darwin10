# rsync-40: restore PowerPC architecture selection

Target: Apple's exact `rsync-40` source in the 10.6.8 release inventory, upstream tag commit `8ef1fe1e3fc7680df681eb7076dd3cc99b2361a2`, source tree `8fbbf58f7cc51fb4fb25dbacc09a2b6f49bab52e`. Before this batch the tracked PowerPC working tree exactly matched the pristine 10.6.8 snapshot.

The Xcode project retains 1 explicit `ARCHS_STANDARD_32_64_BIT` selector. In the Snow Leopard/Xcode 3.2 build generation that standard selector is the Intel 32/64 set and excludes the PPC32 userland target.

Correction: replace that selector with `ARCHS = ppc` in the tracked working source. The pristine release snapshot remains unchanged. Exact delta: `patches/rsync-40-ppc-release-arch.patch`; manifest: `patches/rsync-40-ppc-release-arch.json`.

`tests/test_rsync_40_ppc_release_arch.py` verifies the exact release-to-working delta, patch bytes, selector count and pinned upstream identity. This is source-only validation; no compilation or linking occurs on PowerPC-Darwin.org.
