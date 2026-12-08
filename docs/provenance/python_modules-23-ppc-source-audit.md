# python_modules-23: reviewed unchanged PowerPC Snow source

Apple's annotated `python_modules-23` tag object is
`cb907ca18f042b36145cdb0731a285e625d830f5`, resolving to commit
`c71a53fc5bfd1a689ac6b8e03459c141eaf5a51d`.

Snow Leopard uses `python_modules-21` through 10.6.7 and updates to
`python_modules-23` in 10.6.8. The pristine and active final trees are
identical at `44da60d1ea9f06a7f7edbb923cdccdaad3bd7bd7`.

## Version and architecture orchestration

The top `GNUmakefile` derives
`RC_CFLAGS = $(foreach A,$(RC_ARCHS),-arch $(A))` and builds the installed
Python versions independently. Python 2.5 is the declared `NO64` version.

The shared `Makefile.inc` passes
`ARCHFLAGS="$(RC_CFLAGS)"` to each package's distutils build. The
`make.pl` wrapper implements the 2.5 compatibility boundary by removing
only architecture names containing `64` from `RC_ARCHS` and the paired
`-arch` entries in `RC_CFLAGS`; 32-bit `ppc` is retained.

The Python 2.5 py2app path rebuilds its template executables and explicitly
extracts `ppc` and `i386` slices for the 32-bit compatibility product.
The default py2app path rebuilds its prebuilt template binaries using the
selected `RC_CFLAGS`.

## NumPy universal and endian handling

The default module set includes NumPy 1.5.0b2. Its own source contains the
macOS universal-build fixes that explain why the otherwise-present outer
`numpy/config.h.ed` is not required by this version:

- `npy_config.h` and public `numpyconfig.h` explicitly override
  architecture-dependent long and pointer sizes on `__APPLE__`, selecting
  4 or 8 bytes with `__LP64__`;
- `npy_cpu.h` recognises both `__ppc__` and `__ppc64__`;
- `npy_endian.h` classifies both PowerPC variants as big-endian;
- `npy_fpmath.h` treats PPC/PPC64 Darwin long double as the big-endian
  16-byte double-double representation when applicable.

The pinned Snow Apple GCC/LLVM-GCC target definition independently confirms
that Darwin defines `__ppc__` only for 32-bit PowerPC and `__ppc64__`
only for 64-bit PowerPC, so NumPy's ordered CPU tests select the intended
branch rather than collapsing PPC64 into PPC32.

## 21 to 23 update

The final Snow update is one upstream commit. It introduces the Python 2.5
compatibility subtree and updates the default package set, including NumPy
1.5.0b2 and py2app 0.5.2. The architecture mechanisms above are part of that
exact Apple 10.6.8 source rather than a reconstruction-side patch.

Pinned blobs:

- `GNUmakefile`: `e076415f5681ab4b02747d3eb64d2f68a025effb`
- `Makefile`: `017d966ae1c8eb2f0de8a5a93eb1062717daf651`
- `Makefile.inc`: `b2466c3e7e1b29b132de0dc73906ae96b65111ef`
- `make.pl`: `1bc98f349176c4c1afac8c493ddba53632f27ddd`
- `numpy/Makefile`: `4e09d700ec13d6b0dda41b9b4d77b573af840e59`
- `numpy/numpy-1.5.0b2.tar.gz`: `56da695b81fd07a96a5ba3b40773453be6545cfd`
- `2.5/numpy/Makefile`: `821c58d6d3e45ff48075697d1474cf1dc32725bf`
- `py2app/Makefile`: `639179035973c234502d7d8acd863a1e9025d77c`
- `2.5/py2app/Makefile`: `a471b20b66e530aec35a9d2bf54ac185ef6782e9`

Mutation: **none**. This is static source/package/build-policy/ABI/endian
review only. It does not claim successful Python extension compilation,
NumPy import, py2app executable generation, framework loading or runtime
validation.

No compilation is performed on PowerPC-Darwin.org.
