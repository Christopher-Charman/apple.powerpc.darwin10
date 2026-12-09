# tidy-15.3.6: reviewed unchanged PowerPC Snow source

Acceptance source base: canonical `PowerPC` commit
`ef5f2c447999965d77bfc297d6b5a030d24f062c` after merged PR #389.
The review branch also carries the documentation synchronization prepared by
PR #390; no tidy source mutation is introduced here.

The active and pristine Apple 10.6.8 `tidy-15.3.6` trees are byte-identical
at `2b5b06e8daf3b227e7a65915a4ef08c0154c3102`.

## Release lineage

Apple's manifests select:

- 10.5.1–10.5.2: `tidy-13`
- 10.5.3–10.5.6: `tidy-14`
- 10.5.7–10.5.8: `tidy-15.2`
- 10.6–10.6.4: `tidy-15.3`
- 10.6.5–10.6.8: `tidy-15.3.6`

The final Snow package therefore has a distinct late-Snow lineage; the review
does not claim byte identity with Leopard's earlier tidy package.

## Build architecture policy

Apple's wrapper includes the accepted
`CoreOS/ReleaseControl/Common.make`, which derives compiler architecture
flags from `RC_ARCHS`.

The component intentionally uses two architecture scopes:

- header/library/static-library/dylib steps receive full inherited
  `CFLAGS`, so their configured architecture set is not narrowed;
- `EXECFLAGS` is derived from those flags by removing both
  `-arch ppc64` and `-arch x86_64`, and only `installexes` receives
  `EXECFLAGS`.

This is a symmetric 32-bit executable policy, not an Intel-only exclusion of
PowerPC. The gmake build appends Apple options to inherited `CFLAGS` and
uses those flags for both object compilation and executable/library links.

## Source architecture and endian review

The Mac OS X source path in `include/platform.h` is selected by
`__APPLE__ && __MACH__`, with no PowerPC-vs-Intel split. The other CPU names
found by source search are either classic Mac comments or non-Darwin
Linux/MSVC build cases.

Tidy's UTF-16 byte-order handling is data-encoding logic: the source defines
explicit big-endian and little-endian Unicode BOM constants and chooses
encoding paths from the input encoding rather than host CPU byte order.

No PowerPC-specific source correction is demonstrated.

## Acceptance

Mutation: **none**. The exact Apple 10.6.8 source is accepted unchanged for
the PowerPC working tree, including its deliberate 32-bit-only command
executable policy and full-architecture library policy.

This is static source/build-policy validation only. It does not claim
successful compilation, library ABI behavior, tidy/tab2space execution,
document processing, install-image integration or G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
