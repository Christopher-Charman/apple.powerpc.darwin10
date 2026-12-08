# python23-18: reviewed unchanged PowerPC Snow source

Apple's annotated `python23-18` tag object is
`0725fe81cd7dc4372d368f1296aa7fdaadb187cc`, resolving to commit
`fc8b72f796d964836b28ac15c4da5bfc16bf6591`.

Every Snow Leopard manifest from 10.6 through 10.6.8 uses
`python23-18`. The pristine and active trees are identical at
`98751c8fcb45ef5272d18bc0a9ce21993985314d`.

## Universal PowerPC build path

The component uses Apple's `GNUSource.make`, so XBS `RC_ARCHS` become
compiler and linker `-arch` flags through the shared CoreOS makefiles.
The Python-specific `Makefile.ed` also appends `$(RC_CFLAGS)` to the
generated compiler command.

The outer `GNUmakefile` deliberately removes Python 2.3's historical
`-arch_only ppc` linker restriction because Apple builds this source as a
fat binary. That removal does not remove PowerPC; it allows the selected XBS
architecture set to control the product.

## ABI and byte-order configuration

A single configure result cannot safely describe both Intel and PowerPC
slices. Apple therefore rewrites the generated `pyconfig.h`:

- `SIZEOF_LONG`, `SIZEOF_PTHREAD_T`, `SIZEOF_TIME_T`, and
  `SIZEOF_VOID_P` are selected using `__LP64__`;
- `HAVE_LARGEFILE_SUPPORT` is likewise selected by `__LP64__`;
- `WORDS_BIGENDIAN` is defined only when `__BIG_ENDIAN__` is true.

This makes the same generated header valid for little-endian Intel and
big-endian PowerPC slices instead of freezing host configure values.

The installed config Makefile removes concrete `-arch ...` flags with
`adjustSLF.ed`, preventing later extension builds from being permanently
locked to the architectures used for Apple's system build.

Pinned blobs:

- `GNUmakefile`: `07d0fdf5641bf601351c4b0b566d50622ec64689`
- `Makefile`: `b7b29ef8d557df310444bbce9e46e6492dfa419d`
- `Python-2.3.5.tar.bz2`: `9291e2a0236590fe1dfb57a5f5bcd301951b6263`
- `fix/pyconfig.ed`: `9afdacbf3795b82d58787aa683c88ae8f12295c7`
- `fix/Makefile.ed`: `d859348b6e94712964116e0d765e66619ca57e2e`
- `fix/adjustSLF.ed`: `886f7a6de7b654b0d2d2ca691ee15b432745f9ff`
- `fix/configure.ed`: `2fbfa599de276379ec9daeff709468bc00b80741`

Mutation: **none**. This is static source/build-policy/ABI/endian review only;
it does not claim successful compilation, extension loading, interpreter
execution or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
