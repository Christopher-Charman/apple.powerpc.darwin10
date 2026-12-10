# xar-36.2: reviewed unchanged PowerPC source

Acceptance source base: canonical `PowerPC` commit
`c5fd1547bbce96deadbbc8e1b3d76778a4b400f2` after merged PR #404.

The active and pristine Apple 10.6.8 `xar-36.2` trees are byte-identical
at `5a95e24dbb522c8845278f9d393a232a2861c780`.

That Git tree also exactly matches Apple's public `xar-36.2` tag commit
`94c07aa856664e96b8689b272cec8d85b52493c7` (annotated tag object
`ff864e4f0a158e17a65aecd22ff9ab5264c05c2c`). The tree contains 99
recursive blobs.

## Release lineage and PowerPC build policy

Apple's release manifests select:

- Leopard 10.5.1–10.5.4: `xar-28`;
- Leopard 10.5.5–10.5.8: `xar-30`;
- Snow 10.6–10.6.3: `xar-36`;
- Snow 10.6.4: `xar-36.1`;
- Snow 10.6.5–10.6.8: `xar-36.2`.

The Leopard `xar-30` project file (Apple blob
`27fca9f678dc030d16c415cbb8bb0982180fe372`) constrains its native targets
to `VALID_ARCHS = "ppc i386"`: Apple shipped the Leopard xar product as a
32-bit PowerPC/Intel build, not PPC64.

Snow `xar-36`, `36.1`, and `36.2` replace that older target-level
constraint with the same project-wide architecture list in both Development
and Release:

`ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc";`

This retains the Leopard PPC32 product while adding x86_64. It does not
silently remove a previously selected PPC64 xar target.

## Architecture, width and endian review

The current Snow source remains explicitly PowerPC-aware:

- `xar/lib/lzmaxar.c` selects `LZMA_FILTER_POWERPC` for `__ppc__`,
  `powerpc`, or `__ppc64__`; x86 has a separate filter path;
- `xar/lib/macho.c` recognizes both PPC and PPC64 Mach-O CPU types and
  handles both native and byte-swapped fat/Mach-O headers;
- `xar/lib/util.c` implements `xar_ntoh64` with a native-endian fast path
  and a two-word network-order conversion path, rather than assuming a
  little-endian host;
- archive and AppleDouble serialization uses the standard `hton*` /
  `ntoh*` conversions.

The 36.1 → 36.2 Apple update is one source commit. Its only project-file
changes are version-number bumps. The code changes replace several Base64
length interfaces from `int`/`unsigned int` to `size_t`, including
initializing the signature decode output length as `size_t`. Those changes
are architecture-neutral and improve width correctness rather than imposing
an Intel ABI.

The project continues to set `GCC_MODEL_TUNING = G5` on the native xar
targets, consistent with the retained PowerPC build path.

## Acceptance

Mutation: **none**. The exact Apple `xar-36.2` source is accepted unchanged
for the PowerPC working tree, with the product boundary recorded as PPC32 for
Apple's selected build architectures. Source routines that inspect or filter
PPC64 data remain preserved, but this acceptance does not widen Apple's xar
binary target to PPC64.

This is static source/build-policy reconciliation only. It does not claim
successful compilation, package creation/extraction, signature validation,
LZMA operation, image integration or G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
