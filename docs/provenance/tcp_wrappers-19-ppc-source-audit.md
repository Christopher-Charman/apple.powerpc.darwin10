# tcp_wrappers-19: reviewed unchanged PowerPC Snow source

Acceptance base: canonical `PowerPC` commit
`68f6aea7d7ae28df6877b1d40865e18489a40fbd`, immediately after merged
PR #378 synchronized the `tcl-87` frontier.

The active and pristine Apple 10.6.8 `tcp_wrappers-19` trees are
byte-identical at `ce2d7331b85f3eea00b6876b282efc14a4c18498`.
The package plist identifies tcp_wrappers 7.6-ipv6.4, imported by Apple on
7 April 2008.

## Release lineage

Every checked Snow Leopard manifest from 10.6 through 10.6.8 selects
`tcp_wrappers-19`. Leopard 10.5.1 through 10.5.8 selects the immediate Apple
package predecessor, `tcp_wrappers-18`; this is package lineage rather than
an assertion that the two Apple source tags are byte-identical.

## Build architecture path

Apple's top-level wrapper includes
`CoreOS/ReleaseControl/Common.make` and invokes the bundled source through
`$(MAKE) ... $(Environment) macos`.

The accepted `CoreOSMakefiles-63` path is architecture-generic:

- `ReleaseControl/Common.make` derives
  `CC_Archs = $(RC_ARCHS:%=-arch %)` and exports the generated
  `CFLAGS`/link flags through `$(Environment)`;
- `Standard/Implicit.make` folds `CC_Archs` into both compiler and linker
  flags;
- the tcp_wrappers `macos` target does not replace `CC`, `CFLAGS` or
  `RC_ARCHS`; it only supplies the Darwin feature choices before recursing
  to `all`;
- ordinary objects are compiled with `$(CC) $(CFLAGS) $(CPPFLAGS)`,
  executables link with `$(CFLAGS)`, and the dylib link uses XBS
  `$(RC_CFLAGS)`.

There is no hard-coded Intel architecture list on that selected build path.

## Source architecture and byte-order review

The C/header source contains no PowerPC-vs-Intel compile-time branch and no
Darwin byte-order selector. The built IPv4 net/mask path obtains address,
network and mask values through the same `inet_addr()` representation before
bitwise comparison, so it does not mix host-order and network-order operands.
The socket hostname path uses libc address APIs and byte-wise comparisons.

The bundled `address_range.c` contains a separate manually constructed
32-bit address-range representation, but `address_range.o` is not present in
the MacOS `LIB_OBJ`, `FROM_OBJ`, `TCPDMATCH_OBJ` or `TCPDCHK_OBJ`
lists and therefore is not part of the selected `macos -> all` build.

## Acceptance

Mutation: **none**. The exact Apple 10.6.8 source is accepted unchanged for
the PowerPC working tree.

This is static source/build-policy validation only. It does not claim a
successful tcp_wrappers build, library ABI validation, daemon execution,
network-policy behavior, or G4/G5 runtime validation. No compilation is
performed on powerpc-darwin.org.
