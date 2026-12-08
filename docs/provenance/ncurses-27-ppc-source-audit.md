# ncurses-27: reviewed unchanged PowerPC source

Apple's annotated `ncurses-27` tag object is
`4a5819dfee92780b577be1245803b3b71d0ca17c` and resolves to
`7d3c816590880d07f04039d6bd2325ad78e93a06`.

The exact 10.6.8 release and active PowerPC trees are identical at
`264f40283fb785d408b110bc141907867411eec4`.

## Snow release lineage

Snow Leopard uses `ncurses-27` for 10.6 through 10.6.2, temporarily names
`ncurses-31` in the 10.6.3 manifest, then returns to `ncurses-27` from
10.6.4 through 10.6.8.

The `ncurses-31` tag object is
`43c3be79fefce511b278ced4369d12d016dcc99e` and resolves to
`6d5f02065b8b9e65e11746e8a52dd5393d5e45d0`. It is one repository commit
ahead of `ncurses-27`, but that commit replaces the packaged-source wrapper
with an expanded/generated Xcode-oriented tree rather than representing the
canonical 10.6.8 source baseline. The 10.6.8 manifest explicitly returns to
`ncurses-27`, so this acceptance is pinned to that release owner.

## PowerPC architecture propagation

`ncurses-27/Makefile` includes Apple's
`CoreOS/ReleaseControl/Common.make` and invokes configure through
`$(Environment)`.

The exact owned CoreOS makefiles used by the Snow tree establish the
architecture path:

- `ReleaseControl/Common.make`
  (`0c5fda20e757bd6ca92d9d7487a0356bd59dbcd8`) derives
  `CC_Archs = $(RC_ARCHS:%=-arch %)`;
- `Standard/Implicit.make`
  (`c89ad0514415ad0cdb6526633613d492ba72109d`) folds `CC_Archs` into
  `CC_Flags` and then `CFLAGS`;
- `Common.make` exports non-empty `CFLAGS` into `Environment`;
- `ncurses-27/Makefile`
  (`bd03232163ff748fb0a090fbfc8d49349e62a0e3`) runs
  `$(Environment) .../configure`.

The component therefore inherits the XBS-selected PowerPC architecture rather
than hard-coding Intel. Its build-tool override is limited to
`BUILD_CC=/usr/bin/cc BUILD_CFLAGS="-isysroot /"`, used for ncurses helper
programs that execute on the build host.

## Host/endian portability

The packaged ncurses 5.7 archive is
`d6916072d44221d9eda0f7e53c11c822e4335b44`.

Its GNU platform helpers recognise PowerPC/PowerPC64 and Darwin, including
the Darwin unknown-processor fallback to `powerpc`.

Compiled terminfo representation is explicitly host-endian independent:
`ncurses/tinfo/write_entry.c` defines a `LITTLE_ENDIAN(p,x)` byte-packing
macro and uses it for headers, numeric fields and extended fields.
`read_entry.c` reconstructs stored shorts with byte-oriented
`LOW_MSB`/negative-value helpers rather than native host-order reads.
That preserves the little-endian terminfo file format on a big-endian
PowerPC host.

## Acceptance

Mutation: **none**. The exact 10.6.8 Snow source is accepted as the PowerPC
working source for this component.

This is static source/build-policy/representation review only. It does not
claim successful compilation, universal-binary generation, terminfo database
installation, terminal operation or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
