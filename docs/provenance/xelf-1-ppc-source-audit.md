# xelf-1: reviewed unchanged PowerPC source

Acceptance source base: canonical `PowerPC` commit
`c1007e057be0d296942d564ef0a30459429b9b8b` after merged PR #407.

The active and pristine Apple 10.6.8 `xelf-1` trees are byte-identical at:

`5f8d9e9fa8a6b330d925f675a502936d603a57f4`

The same tree is Apple's public `xelf-1` tag tree: annotated tag
`1dca42262cf4b78193f2c187a7b855c8255dbfe3`, commit
`4735b3079ab065c6f266c891bef1ced05d8db14b`. The package contains 97
recursive blobs.

## Release lineage

Every Apple manifest from Leopard 10.5.1 through 10.5.8 and every Snow
Leopard manifest from 10.6 through 10.6.8 selects the exact same
`xelf-1` release. This gives direct shipped-PowerPC continuity rather than
requiring an inference from a different predecessor version.

## Build and architecture policy

The package is Apple's Flex 2.5.4 developer-tool wrapper. Its top-level
`Makefile` includes `CoreOS/ReleaseControl/GNUSource.make`, so the native
build is driven by XBS `RC_ARCHS` rather than a hard-coded Intel build list.

After installation it loops over `$(RC_ARCHS)` and removes **both**
`ppc64` and `x86_64` slices from the installed `flex-2.5.4` executable.
The policy is therefore explicitly symmetric: the shipped command is a
32-bit tool, retaining PPC32 and i386 rather than excluding PowerPC.

The Flex makefile uses the configured compiler and inherited CFLAGS/LDFLAGS
for its executable and static library. The actual Flex source list is generic
C/Yacc/Lex source; the reviewed build inputs contain no PPC-vs-Intel source
selection. The checked-in configuration template contains no host
endianness or CPU-size constant that would override compiler/platform
detection.

The wrapper's `lex.sh` simply dispatches to the installed
`flex-2.5.4`, adding the Unix2003 `-X` mode when appropriate; it has no
architecture branch.

## Acceptance

Mutation: **none**. The exact Apple `xelf-1` source is accepted unchanged.
The supported product boundary is the same 32-bit PPC tool Apple shipped
through Leopard and continued to carry unchanged through Snow Leopard.

This is static source/build-policy reconciliation only. It does not claim
successful compilation, flex/lex generation, generated-source correctness,
toolchain integration, image integration or G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
