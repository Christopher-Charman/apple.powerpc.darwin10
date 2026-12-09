# tcsh-63.2: reviewed unchanged PowerPC Snow source

Acceptance source base: canonical `PowerPC` commit
`0cc7a8cc2a6e1cfbf82992fa87b1d917fb473ade` after merged PR #381.
The review branch also carries the documentation synchronization prepared by
PR #382; no tcsh source mutation is introduced here.

The active and pristine Apple 10.6.8 `tcsh-63.2` trees are byte-identical
at `398cebc2b41efbb58e4eae0e902f75b38b5731cd`.

Apple's package is tcsh 6.15.00. The plist records upstream archive SHA-1
`d24f7bf27e80222a6293b6629c14db547f0b7387` and an Apple import date of
23 January 2008.

## Release lineage

Every checked Leopard manifest from 10.5.1 through 10.5.8 selects
`tcsh-60`. Snow 10.6 through 10.6.2 selects `tcsh-63.1`; 10.6.3 through
10.6.8 selects `tcsh-63.2`. This is package lineage, not a claim that the
releases are byte-identical.

## Build architecture path

The Apple wrapper includes
`CoreOS/ReleaseControl/GNUSource.make`. That file includes
`ReleaseControl/Common.make`, configures through `$(Environment)`, and
passes the same environment to make.

The accepted `CoreOSMakefiles-63` path derives
`CC_Archs = $(RC_ARCHS:%=-arch %)`, folds those flags into compiler and
linker flags, and exports the resulting `CFLAGS` and `LDFLAGS` through
`$(Environment)`. The tcsh wrapper supplies Darwin feature/compiler options
through `Extra_CC_Flags`; it contains no hard-coded Intel architecture
selection.

## Retained PowerPC source paths

The shipped Apple `host.defs.patch` is specifically an x86_64 naming update
that retains the existing PowerPC entries. The resulting OS X host table maps
`__ppc__` to host type `powermac` and machine type `powerpc`.
The bundled `config.sub` accepts both `powerpc` and `powerpc64`; the
Darwin case in `config.guess` derives its CPU from `uname -p` rather than
forcing an Intel machine name.

The legacy `NEEDwait` fallback documents support for both big- and
little-endian systems and applies its little-endian layout specifically to
the x86-family condition; it is not an Intel-only global structure layout.

## Acceptance

Mutation: **none**. The exact Apple 10.6.8 source is accepted unchanged for
the PowerPC working tree.

This is static source/build-policy validation only. It does not claim a
successful tcsh build, shell behavior, job-control semantics, install-image
integration, or G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
