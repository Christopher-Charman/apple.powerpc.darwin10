# wxWidgets-13: reviewed unchanged PowerPC Snow source

Acceptance source base: canonical `PowerPC` commit
`afb3978218c8df384b396c4b67d06407829e4735` after public status synchronization through `webdavfs-293.2`
in merged PR #402.

The active and pristine Apple 10.6.8 `wxWidgets-13` trees are
byte-identical at:

`91f0c4e39d1bccd4496e9df3c90a8d191304a86c`

The tree contains 16 recursive blobs (plus the `fix/` tree entry). The
bundled upstream source archive is `wxPython-src-2.8.8.1.tar.bz2`, pinned
in Git as blob `fcbccdef44f7ddd28d1602f676c39f40fd687873`
(27,712,841 bytes).

## Release lineage

Every Leopard 10.5.1–10.5.8 manifest selects `wxWidgets-11`. Every Snow
Leopard manifest from 10.6 through 10.6.8 selects `wxWidgets-13`.

Unlike several unchanged components, acceptance therefore does not rely on
the exact Snow source release having shipped on PowerPC Leopard. The Snow
wrapper itself carries explicit multi-architecture PowerPC handling and is
reviewed on that basis.

## Architecture and ABI boundary

Apple's top-level `GNUmakefile` sets a 10.5 deployment target but does not
replace XBS architecture selection with an Intel-only list.

The component `Makefile` includes
`CoreOS/ReleaseControl/GNUSource.make` and forwards the inherited
`CFLAGS`, `CXXFLAGS`, `LDFLAGS`, and `CPPFLAGS` into the wxWidgets
configure/build environment. The wxPython wrapper separately passes
`ARCHFLAGS='$(RC_CFLAGS)'` to both `setup.py build_ext` and installation,
so its native Python extension build uses the XBS-selected architecture flags.

Apple's checked-in fix scripts deliberately turn configuration results that
would otherwise describe one configure host into per-architecture compiler
decisions suitable for the universal build:

- `fix/setup.h.ed` defines `__POWERPC__` for either `__ppc__` or
  `__ppc64__`, and `__INTEL__` for `__i386__` or `__x86_64__`;
- the same patch derives `WORDS_BIGENDIAN` from `__BIG_ENDIAN__`;
- `SIZEOF_VOID_P`, `SIZEOF_LONG`, and `SIZEOF_SIZE_T` are selected from
  `__LP64__`, preserving PPC32/PPC64 width differences;
- `fix/platform.h.ed` extends the source's PPC conditional to `__ppc64__`
  and its i386 conditional to `__x86_64__`;
- `fix/configure.ed` bypasses the old host-name-specific
  `powerpc-*-darwin*` configure case while the architecture macro is supplied
  by the per-compilation `setup.h` logic above.

The install rule removes generated `-arch <cpu>` fragments from installed
wx-config scripts after the build, avoiding a single build-time architecture
being baked into downstream consumer flags.

No Apple wrapper or fix script introduces an Intel-only architecture selector
that excludes PPC32 or PPC64.

## Acceptance

Mutation: **none**. The exact Apple 10.6.8 `wxWidgets-13` package is
accepted unchanged for the PowerPC working tree.

This is static source/build-policy reconciliation only. It does not claim
successful wxWidgets or wxPython compilation, linking, Carbon/OpenGL/media
operation, Python extension loading, image integration, or G4/G5 runtime
validation.

No compilation is performed on PowerPC-Darwin.org.
