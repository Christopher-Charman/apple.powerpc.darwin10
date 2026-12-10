# zlib-23.4: cumulative PowerPC source acceptance

Acceptance source base: canonical `PowerPC` commit
`e58a2f2f75d95ab17489276a0a8adb2ec480e8ad` after merged PR #412.

The canonical working tree already contains the scoped PPC32 Release-architecture
restoration merged by PR #111. This acceptance does **not** widen that correction.
It independently pins the complete current `zlib-23.4` state against pristine
Snow Leopard 10.6.8.

## Exact cumulative state

- pristine 10.6.8 tree:
  `8629af342e92903696cb2748281e70dff1905f93`
- active PowerPC tree:
  `1891f3980c2cd5b0ffdc8eae159167fe67b5cb1c`
- both trees contain 249 recursive entries, including 212 blobs
- sole differing leaf:
  `zlib.xcodeproj/project.pbxproj`
- pristine project blob:
  `f54fcc6d636f89cf40a90bc59f28152b9a5f58fa`
- active project blob:
  `45d53dd6a229d3a37b5f9fb6da087d0fc4f8b4cb`

The leaf delta remains exactly the one configuration-local change recorded by
PR #111:

`ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";`

becomes:

`ARCHS = ppc;`

No other zlib source or build file differs from Apple's 10.6.8 package.

## Upstream identity and release lineage

The pristine tree is exactly Apple's public `zlib-23.4` tag tree:

- annotated tag: `7a6552c58aa419096ec36e5fd7ca68441b5de69f`
- commit: `5d9eb085df507d15bb537b217e336693f3f368a9`
- tree: `8629af342e92903696cb2748281e70dff1905f93`

Apple's release manifests select:

- Leopard 10.5.1–10.5.8: `zlib-18`;
- Snow 10.6–10.6.2: `zlib-22`;
- Snow 10.6.3: `zlib-23.0.1`;
- Snow 10.6.4–10.6.8: `zlib-23.4`.

The Leopard `zlib-18` wrapper already builds through
`CoreOS/ReleaseControl/GNUSource.make`, giving a direct historical PowerPC
build route for the same zlib 1.2.3 source family.

## Architecture boundary

The Snow package has two relevant build paths:

- the Xcode Release configuration in pristine `zlib-23.4` selects
  `ARCHS_STANDARD_32_64_BIT`, which in the Snow Xcode generation is the
  Intel standard 32/64 set and omits PowerPC;
- the bundled zlib Makefile itself already carries
  `-arch ppc -arch i386 -arch x86_64` in both `CFLAGS` and
  `LDSHARED`.

PR #111 therefore restores the missing PPC32 Xcode product selection without
inventing a PPC64 zlib target or changing the portable library implementation.

The reviewed zlib core has no `__ppc__` versus `__i386__` implementation
split and no checked-in `WORDS_BIGENDIAN` / `BYTE_ORDER` host override.
PowerPC references in the source are portability/performance comments or
non-Darwin auxiliary build material, not an Intel-only Darwin code path.

## Acceptance

The existing #111 restoration is accepted as the complete cumulative PowerPC
working state for `zlib-23.4`. The historical patch/provenance is bound to
this independent acceptance. No additional zlib source mutation is introduced.

This is static source/build-setting validation only. It does not claim
successful compilation, linking, compression/decompression behavior, ABI
integration, image integration or G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
