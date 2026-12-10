# zlib-23.4: restore PowerPC Release architecture

Target: Apple's exact `zlib-23.4` source in the 10.6.8 release inventory, upstream tag commit `5d9eb085df507d15bb537b217e336693f3f368a9`, source tree `8629af342e92903696cb2748281e70dff1905f93`. Before this edit the tracked PowerPC working tree exactly matched the pristine 10.6.8 snapshot.

The project has one Release build configuration and explicitly selects `ARCHS_STANDARD_32_64_BIT`. For the Snow Leopard Xcode 3.2 generation that standard 32/64 selector is the Intel architecture set and excludes PPC. The source itself is portable and the parent restoration target is PPC32 userland.

Correction: select `ARCHS = ppc` in the working Release configuration. The pristine release tree remains byte-for-byte unchanged. Exact delta: `patches/zlib-23.4-ppc-release-arch.patch`; manifest: `patches/zlib-23.4-ppc-release-arch.json`.

`tests/test_zlib_ppc_release_arch.py` verifies the exact release-to-working delta, patch bytes and pinned upstream identity. This is source-only validation; no compilation or linking occurs on PowerPC-Darwin.org.

PR #414 independently accepted this PPC32 stage. The final PowerPC working state was subsequently widened to the historically evidenced PPC32/PPC64 pair; see [`zlib-23.4-ppc64-release-arch.md`](zlib-23.4-ppc64-release-arch.md) and the cumulative [`zlib-23.4-ppc-source-audit.md`](zlib-23.4-ppc-source-audit.md).
