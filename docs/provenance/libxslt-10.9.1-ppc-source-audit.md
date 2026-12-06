# libxslt-10.9.1: reviewed unchanged PowerPC source

## Source identity

Apple's annotated `libxslt-10.9.1` tag is object
`a2579a49570c9fe392d40396d0bff3049978d987` and resolves to commit
`8850e8bb34e691a38d46526fe7f191b2c50e2075`. The pristine Snow release
and active PowerPC component trees are identical at
`cff2edcf28f212c50daf3058e1921d8bf4829540`.

Reviewed public/release blobs match exactly:
- top-level `Makefile`: `2c2950b5aa84789bfb67626fcc02310998225bcd`
- `libxslt/config.h.in`: `1b61d2bb71c887bdc97b50f4d534b4328179bb32`
- `libxslt/configure.in`: `a7edf2b40f5f6d01a9e4656d9adc1fee72759ce3`
- `libxslt/libxslt/functions.c`: `456fa1d7edee471140782202cd00050f3c3258f3`

The Snow baseline `libxslt-10.1` is annotated object
`21324ba1a22677fa23ce93e34be676ed1ebf0072`, commit
`719aa32283e991c5db70a10b675521a7b310cda7`. The 10.1 → 10.9.1
comparison is two upstream commits. Its seven changed paths are
`NMakefile`, `libxslt.plist`, two Windows resource files,
`libxslt/libxslt/functions.c`, `libxslt/win32/Makefile.msvc` and
`libxslt/win32/configure.js`. The only Darwin C implementation delta is
`functions.c`.

## Configure and source-width review

The top-level build includes
`CoreOS/ReleaseControl/GNUSource.make` with `--without-python` and
`--disable-static`. As with libxml2, configure therefore runs in one shared
build tree under the inherited multi-architecture compiler environment.

For this exact source:
- `config.h.in` has no `WORDS_BIGENDIAN` or `SIZEOF_*` definitions;
- `configure.in` has no `AC_C_BIGENDIAN` or `AC_CHECK_SIZEOF` probe;
- tracked C/header source has no `__i386__`, `__x86_64__`, `__ppc__`
  or `__ppc64__` implementation split;
- pointer arrays are sized with native `sizeof(void *)`.

The Snow `generate-id()` update in `functions.c` changes the identifier
basis from an `unsigned long` value derived from the node address to a
signed `long` difference between the node pointer and its document pointer.
That code remains pointer-width-safe on Darwin's ILP32 and LP64 data models:
`long` and data pointers are both 32-bit in PPC32 and both 64-bit in PPC64.
The change also adds namespace-node document selection and is not
CPU-family-specific.

The exact libxml2 Snow dependency used by this release has already been
accepted independently with no PowerPC source mutation, including its own
configure/endian/width review.

## Acceptance

Mutation: **none**. The exact Snow source is accepted as the PowerPC working
source. Validation is static source/build-policy review only; it does not
establish compilation, linkage, universal slice contents, XSLT/EXSLT runtime
behavior, ABI compatibility or execution.

No compilation or linking is performed on PowerPC-Darwin.org.
