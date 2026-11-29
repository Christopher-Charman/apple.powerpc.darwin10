# libstdcxx-39: restore GCC 4.2.1 PowerPC64 multilib definition

Target: Apple's exact `libstdcxx-39` source from the 10.6.8 release inventory, upstream tag commit `dac27f80215d2c496945244c2cc83fadca676335`, pristine source tree `93428c92b0acac6a9d9e51593a502426b941e997`. Before this restoration the tracked PowerPC working tree was identical to the pristine 10.6.8 snapshot.

## Removed suppression

The GCC 4.2.1 branch of the Snow Leopard Makefile applies `patches-4.2.1/noppc64.patch`. That Apple patch changes GCC's `gcc/config/rs6000/t-darwin8` from:

```
MULTILIB_OPTIONS = m64
MULTILIB_DIRNAMES = ppc64
```

to commented-out definitions. The project otherwise retains PowerPC64-aware output handling: its post-install step explicitly handles a `ppc64` library directory and creates `powerpc64-apple-darwin...` header links. The sibling `libstdcxx_40-5` source likewise retains PPC64 post-install handling and does not carry the `noppc64.patch` suppression.

## Restoration

The PowerPC development tree no longer lists `noppc64.patch` in the GCC 4.2.1 `AEP_Patches` sequence. The patch file itself is retained untouched as Apple-source evidence; only its application is disabled. All other Apple 10.6.8 libstdc++ patches remain in their original order.

This is intentionally narrower than rewriting GCC configuration. It restores the upstream Darwin PowerPC64 multilib definition already present in the bundled GCC 4.2.1 source while preserving the rest of Apple's Snow Leopard adaptation set.

Exact working-tree delta: `patches/libstdcxx-39-ppc64-multilib.patch`. Machine-readable provenance: `patches/libstdcxx-39-ppc64-multilib.json`.

`tests/test_libstdcxx_39_ppc64_multilib.py` verifies the exact pristine-to-working Makefile delta, confirms the preserved Apple patch is the PPC64 suppression mechanism, and checks that the existing PPC64 post-install/header handling remains present.

No compilation, linking, installation, or hardware validation is performed on PowerPC-Darwin.org.
