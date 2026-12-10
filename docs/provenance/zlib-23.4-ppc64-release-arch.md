# zlib-23.4: restore the PowerPC 32/64 Release pair

This is a second, narrower correction on top of the PPC32 restoration merged
by PR #111 and cumulatively accepted by PR #414.

## Demonstrated gap

Apple's pristine Snow Leopard Xcode Release configuration selects
`ARCHS_STANDARD_32_64_BIT`: the product is intentionally a 32/64-bit
library, but Snow's standard set is Intel-only. PR #111 replaced that selector
with `ppc`, restoring PPC32 but collapsing the original 32/64 product policy.

The PPC64 counterpart is independently evidenced:

- Leopard 9A581 builds `zlib-18` with an explicit
  `RC_ARCHS = "ppc ppc64 i386 x86_64"` override;
- Snow retains a 64-bit zlib product through its pristine
  `ARCHS_STANDARD_32_64_BIT` selector;
- zlib-23.4's core implementation has no PPC-vs-Intel implementation split or
  checked-in host-endian override;
- the ARM accelerated paths are explicitly architecture-guarded:
  `adler32.c` selects the vector implementation only under `__arm__` /
  `_ARM_ARCH_6`, and the two ARM assembly files likewise gate their bodies on
  ARM architecture macros. They were already members of Snow's Intel Xcode
  Sources phase, so their presence is not an ARM-only product constraint;
- the root GNU wrapper remains a separate XBS `RC_ARCHS`-driven path. The
  checked-in generated `zlib/Makefile` is not the Xcode architecture
  authority and its historical `ppc i386 x86_64` flags do not establish a
  deliberate PPC64 exclusion.

## Correction

The active Xcode Release project now selects:

`ARCHS = "ppc ppc64";`

This preserves the pristine project's 32/64-width intent while replacing the
Intel pair with the directly evidenced PowerPC pair. It does not modify zlib
implementation source or the immutable 10.6.8 release snapshot.

Historical stages remain explicit:

1. PR #111: Intel-only standard 32/64 selector → `ppc` (PPC32 restoration).
2. PR #414: independent cumulative acceptance of that PPC32 state.
3. This correction: `ppc` → `ppc ppc64`, based on the preserved Snow
   32/64 product policy plus Leopard's explicit PPC64 zlib precedent.

Exact incremental patch:
`patches/zlib-23.4-ppc64-release-arch.patch`.

This is source/build-policy validation only. No compilation, linking,
compression/decompression execution, image integration, or G4/G5 runtime
validation is performed on PowerPC-Darwin.org.
