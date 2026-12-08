# pyobjc-26: reviewed unchanged PowerPC Snow source

Apple's annotated `pyobjc-26` tag object is
`cc7ae0946b1a5a0fe246987bf175d10984394623`, resolving to commit
`714ff78f62317e84efa8da851c545aff32369348`.

Every Snow Leopard manifest from 10.6 through 10.6.8 uses
`pyobjc-26`. The pristine and active trees are identical at
`831484b9d6ad1bd6b000d8dcb2317c4aea42e540`.

## Apple architecture propagation

The outer `GNUmakefile` derives
`RC_CFLAGS = $(foreach A,$(RC_ARCHS),-arch $(A))` and exports it before
launching each Python-version build. The inner `Makefile` passes that exact
set to every PyObjC package as:

`ARCHFLAGS="$(RC_CFLAGS) -D_FORTIFY_SOURCE=0"`.

This is the architecture input used by Python distutils for native extensions.

The outer wrapper also contains the historical
`RC_ARCHS='$(RC_ARCHS) -g'` recursive-make argument. That line is retained
unchanged in later Apple pyobjc tags and is not the native-extension flag
source: `RC_CFLAGS` has already been exported from the real architecture
list, and the inner install path explicitly uses `RC_CFLAGS` as
`ARCHFLAGS`. No PowerPC correction is introduced merely to rewrite this
packaging convention.

## Native PowerPC ABI support

The checked-in PyObjC core includes dedicated Darwin PowerPC support:

- `setup.py` compiles both PowerPC32 and PowerPC64 libffi sources, including
  `ppc-darwin.S`, `ppc-darwin_closure.S`,
  `ppc-ffi_darwin.c`, and `ppc64-darwin_closure.S`;
- `fficonfig.h` defines big-endian `BYTEORDER 4321` and
  `WORDS_BIGENDIAN` for both `__ppc__` and `__ppc64__`;
- `ffi.h` selects `POWERPC_DARWIN` for those architecture macros;
- `libffi_support.m` contains explicit PPC32/PPC64 argument, return,
  boolean, variadic-float and structure-return ABI handling;
- `objc_support.m` contains PowerPC return-value handling for short/char
  Objective-C method results.

The tree therefore contains architecture-specific PowerPC implementation
rather than relying on an untested generic fallback.

Pinned blobs:

- `GNUmakefile`: `36b49125c709c087cf089eae899c4d76913f7499`
- `Makefile`: `0a25765d7f0882ef6c5ffef6e53c432daec0db8c`
- `pyobjc/pyobjc-core/setup.py`: `460d97fab11132d0224f7212c4ddd8af623fd445`
- `libffi-src/include/fficonfig.h`: `217249071dcf48672199140a17805c387d5ee05a`
- `libffi-src/include/ffi.h`: `3d39064350e9d4dc918a7f99cdf6a72dfe5684c1`
- `Modules/objc/libffi_support.m`: `6d973014aa86bb13ce9d06077017d5082df39668`
- `Modules/objc/objc_support.m`: `57d742e264b4d2bb2cecd46b2dd63ade4cda8c32`

Mutation: **none**. This is static source/build-policy/ABI review only. It
does not claim successful Python extension compilation, Objective-C bridge
execution, framework loading, FFI calls or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
