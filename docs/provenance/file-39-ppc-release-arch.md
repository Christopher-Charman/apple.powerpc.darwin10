# file-39: restore PowerPC architecture selection

Target: Apple's exact `file-39` source in the 10.6.8 release inventory, upstream tag commit `3f61a0e08eb442a32c61b978559a9a24a1152463`, source tree `d9ea6e331715cc7e13b4f95021151bcfb4d4f35e`. Before this batch the tracked PowerPC working tree exactly matched the pristine 10.6.8 snapshot.

The Xcode project retains 1 explicit `ARCHS_STANDARD_32_64_BIT` selector. In the Snow Leopard/Xcode 3.2 build generation that standard selector is the Intel 32/64 set and excludes the PPC32 userland target.

Correction: replace that selector with `ARCHS = ppc` in the tracked working source. The pristine release snapshot remains unchanged. Exact delta: `patches/file-39-ppc-release-arch.patch`; manifest: `patches/file-39-ppc-release-arch.json`.

`tests/test_file_39_ppc_release_arch.py` verifies the exact release-to-working delta, patch bytes, selector count and pinned upstream identity. This is source-only validation; no compilation or linking occurs on PowerPC-Darwin.org.
