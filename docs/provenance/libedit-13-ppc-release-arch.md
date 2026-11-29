# libedit-13: restore PowerPC Release architecture

Target: Apple's exact `libedit-13` source in the 10.6.8 release inventory, upstream tag commit `46949325c7936bed69030cca5101e7cd34a16d9c`, source tree `13615e39a599110aad2a4306cdfa2eb58cb744b9`. Before this edit the tracked PowerPC working tree exactly matched the pristine 10.6.8 snapshot.

The Xcode project has a Release build configuration that explicitly selects `ARCHS_STANDARD_32_64_BIT`. In the Snow Leopard/Xcode 3.2 build generation that selector is the Intel 32/64 set and therefore excludes the PPC32 userland target.

Correction: select `ARCHS = ppc` in the working Release configuration. The pristine release tree remains unchanged. Exact delta: `patches/libedit-13-ppc-release-arch.patch`; manifest: `patches/libedit-13-ppc-release-arch.json`.

`tests/test_libedit_ppc_release_arch.py` verifies the exact release-to-working delta, patch bytes and pinned upstream identity. This is source-only validation; no compilation or linking occurs on PowerPC-Darwin.org.
