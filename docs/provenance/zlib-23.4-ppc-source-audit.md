# zlib-23.4: cumulative PowerPC source acceptance

Final acceptance base: canonical `PowerPC` after merged PR #414, extended by
the separately evidenced PPC64 Release-width restoration in this change.

## Exact cumulative state

- pristine Apple 10.6.8 / public `zlib-23.4` tree:
  `8629af342e92903696cb2748281e70dff1905f93`
- final active PowerPC tree:
  `063cbbd5cf45ecbfc80f5d076e04ecee89f0f67d`
- both trees contain 249 recursive entries / 212 blobs
- sole differing leaf:
  `zlib.xcodeproj/project.pbxproj`
- pristine project blob:
  `f54fcc6d636f89cf40a90bc59f28152b9a5f58fa`
- final active project blob:
  `944fa603a9872b72f986c8e5e61179cbcfc6a8ab`

The complete pristine-to-active leaf delta is:

`ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";`

→

`ARCHS = "ppc ppc64";`

No implementation source differs from Apple's 10.6.8 package.

## Provenance chain

The cumulative state deliberately preserves two historical stages:

1. PR #111 restored PPC32 by changing Snow's Intel-only standard 32/64
   selector to `ARCHS = ppc`.
2. PR #414 independently accepted that conservative PPC32 cumulative state.
3. The subsequent PPC64 correction restores the second PowerPC width because
   the pristine Snow target is explicitly a 32/64 product and Leopard
   `zlib-18` explicitly built `ppc ppc64 i386 x86_64`.

The original #111 patch remains historical provenance. The incremental
PPC32→PPC32/PPC64 patch is
`patches/zlib-23.4-ppc64-release-arch.patch`.

## Release lineage and architecture evidence

Apple release manifests select:

- Leopard 10.5.1–10.5.8: `zlib-18`;
- Snow 10.6–10.6.2: `zlib-22`;
- Snow 10.6.3: `zlib-23.0.1`;
- Snow 10.6.4–10.6.8: `zlib-23.4`.

Leopard 9A581 gives direct PPC64 product precedent:
`zlib-18` has a project-specific
`RC_ARCHS = "ppc ppc64 i386 x86_64"` override.

Snow's pristine Xcode target replaces that with
`ARCHS_STANDARD_32_64_BIT`, preserving two widths but mapping them to the
Intel family. Restoring `ppc ppc64` therefore preserves the Snow product's
width policy rather than inventing a new 64-bit library class.

The implementation remains portable across that boundary:

- core C source has no PPC-vs-Intel implementation selector or checked-in
  host-endian override;
- `adler32.c` / `inffast.c` select ARM optimization only under ARM
  architecture macros;
- the two ARM assembly sources are guarded on `_ARM_ARCH_6` and already
  coexist in Snow's non-ARM Xcode Sources phase;
- the root GNU/XBS wrapper is a separate `RC_ARCHS`-driven path.
  The checked-in generated `zlib/Makefile` is not the Xcode architecture
  authority and its historical `ppc i386 x86_64` flags do not establish a
  deliberate PPC64 exclusion.

## Acceptance

The final cumulative working state is accepted as the PowerPC 32/64 zlib
source/build-policy restoration. The immutable release snapshot remains
unchanged.

This is static source/build-setting validation only. It does not claim
successful compilation, linking, compression/decompression behavior, ABI
integration, image integration or G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
