# libxml2-21.11.1: reviewed unchanged PowerPC source

## Source identity

Apple's annotated `libxml2-21.11.1` tag is object
`9814ea6ae9d7a96d9f57232bb34d741f918c5529` and resolves to commit
`6e4870492f8409b3a2c39159c447f4db98b40967`. The pristine 10.6.8 release
and active PowerPC component trees are identical at
`72340bc682b64623434ce3e69da19bc94712a3f2`.

Reviewed public/release blobs match exactly:
- top-level `Makefile`: `132d96c794e21d39c21bac70eaf49b616a00b00c`
- `libxml2/config.h.in`: `1285789027d41326883ef36acd5579d3acb0bb4f`
- `libxml2/configure.in`: `0d42da0d1cb1effe8578c23fa9e19f1ab85a0474`
- `libxml2/parser.c`: `3902e768df74c77b897247a0677cabe881ec6551`
- `libxml2/xpath.c`: `6283a065bbf769988d24db5e5890b8f02c3efd96`

The Snow baseline `libxml2-21` is annotated object
`215f4dad0f771fe9308c5c2215455522125975d8`, commit
`1727d2fb2f5fad56a3dad1f1244143a23958f19b`. The 21 → 21.11.1 comparison
is two upstream commits. Its six changed paths are `NMakefile`,
`libxml2/parser.c`, `libxml2/version.rc`,
`libxml2/win32/Makefile.msvc`, `libxml2/win32/configure.js`, and
`libxml2/xpath.c`. The Darwin C changes are parser/XPath correctness and
cleanup changes; the remaining paths are Windows build/version support.

## Configure and ABI review

The project includes
`CoreOS/ReleaseControl/GNUSource.make`. That wrapper creates one build
directory and invokes configure with the inherited compiler environment, whose
compiler flags can contain all requested release architectures. This makes
configure-generated ABI constants a material review point.

For this exact libxml2 2.7.3-derived tree:
- `config.h.in` has no `WORDS_BIGENDIAN` or `SIZEOF_*` definitions;
- `configure.in` has no `AC_C_BIGENDIAN` or `AC_CHECK_SIZEOF` probe;
- the generated configuration is dominated by header/function availability,
  socket API type selection, IPv6 and library feature checks;
- the tracked C/header source has no `__i386__`, `__x86_64__`,
  `__ppc__`, or `__ppc64__` implementation branch.

The source handles network port byte order with `htons`. Width-sensitive
internal code uses compile-time/native `sizeof(long)`, `sizeof(void *)`,
`sizeof(size_t)` and related expressions directly, rather than a single
configure-substituted integer width shared by different slices.

This differs from projects such as MySQL whose generated configuration
contains architecture-dependent `SIZEOF_*` and endianness values. No
equivalent correction is needed here.

## Acceptance

Mutation: **none**. The exact Snow source is accepted as the PowerPC working
source. Validation is static source/build-policy review only; it does not
establish compilation, linkage, universal slice composition, XML/HTML parser
runtime behavior, ICU integration, ABI compatibility or execution.

No compilation or linking is performed on PowerPC-Darwin.org.
