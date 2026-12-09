# wxWidgets-13: reviewed unchanged PowerPC Snow source package

Acceptance source base: the cumulative branch carrying accepted
`webdavfs-293.2` state after PR #401 preparation. The public frontier is
advanced separately after each canonical merge.

The active and pristine Apple 10.6.8 `wxWidgets-13` trees are byte-identical
at `91f0c4e39d1bccd4496e9df3c90a8d191304a86c`. The tracked package contains
16 blobs / 17 recursive entries including trees.

## Package provenance boundary

Apple's XBS wrapper sets `VERSION = 2.8.8.1` and builds the bundled
`wxPython-src-2.8.8.1.tar.bz2` blob
`fcbccdef44f7ddd28d1602f676c39f40fd687873`.

The accompanying `wxWidgets.plist` is less specific: it records
`OpenSourceVersion = 2.8` and an older wxPython CVS export string. This audit
preserves that Apple metadata discrepancy rather than treating the plist as
the exact bundled-archive version authority.

The architecture evidence below is therefore pinned to Apple's actual XBS
wrapper and fix scripts applied to the extracted archive.

## XBS architecture path

The extracted wxWidgets build uses Apple's GNU/XBS path:

- `Makefile` includes `CoreOS/ReleaseControl/GNUSource.make`;
- the accepted CoreOS makefiles derive compiler/linker `-arch` flags from
  `RC_ARCHS` and pass them through configure/make;
- the wrapper preserves those `CFLAGS`, `CXXFLAGS` and `LDFLAGS`;
- `Makefile.wxPython` passes `ARCHFLAGS='$(RC_CFLAGS)'` to Python
  extension builds.

The wrapper removes `-arch` strings from installed `wx-config` metadata
after the binaries are built; that cleanup does not alter the architecture
used to compile the package.

## Explicit PowerPC, LP64 and endian handling

Apple's `fix/setup.h.ed` rewrites the generated wx setup header so that:

- `__ppc__` or `__ppc64__` defines `__POWERPC__`;
- `__i386__` or `__x86_64__` defines `__INTEL__`;
- `WORDS_BIGENDIAN` follows `__BIG_ENDIAN__`;
- `SIZEOF_VOID_P`, `SIZEOF_LONG` and `SIZEOF_SIZE_T` are selected from
  `__LP64__`.

`fix/platform.h.ed` independently extends wx's platform tests to recognize
both `__x86_64__` and `__ppc64__`.

These are direct Apple source-package accommodations for PowerPC and
PowerPC64 rather than generic tree-identity inference.

## Release lineage

Every checked Leopard 10.5.1–10.5.8 manifest uses `wxWidgets-11`; every
Snow 10.6–10.6.8 manifest uses `wxWidgets-13`. This is package lineage, not
a claim that the Leopard and Snow source archives are identical.

## Acceptance

Mutation: **none**. The exact Apple 10.6.8 package is accepted unchanged for
the PowerPC working tree.

The bundled compressed archive is retained byte-for-byte; this audit validates
the tracked package, XBS wrapper and Apple architecture-fix layer. It does not
claim a fresh archive extraction/build result.

No compilation, linking, Python extension loading, wx GUI behavior, Carbon
runtime behavior, image integration or G4/G5 runtime validation is performed
on PowerPC-Darwin.org.
