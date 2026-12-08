# swig-4: reviewed unchanged PowerPC Snow source

Acceptance base: canonical `PowerPC` commit
`6f367aeb80ea50fffa4e43422a24acf3d6f1e7f8`, immediately after merged
PR #372.

Apple's active and pristine 10.6.8 `swig-4` trees are byte-identical at
`76440222b91c951be73eaf54d6bee52ee1bd7972`. Apple's public
`swig-4` tag resolves through annotated tag
`9cb9f015196ac5d3c66147d3500c5ecf6de30d80` to commit
`836b57789cfccd03662b04e476b4c1101f3fe536`, whose tree is the same
`76440222...`.

The package is SWIG 1.3.31. `swig.plist` records upstream archive SHA-1
`3369543fa178bdeaa597dba806be04b9c8d0f12c`.

## Historical continuity

Every checked Apple release manifest from Mac OS X 10.5.1 through 10.5.8 and
10.6 through 10.6.8 selects the exact same `swig-4` source release.

The repository's Darwin 9A581 build manifest supplies global
`RC_ARCHS = "ppc i386"` and assigns SWIG version 4 without a SWIG-specific
architecture override. The final Snow source is therefore not a later
Intel-only replacement: it is the same Apple source package previously used
on PowerPC Leopard.

## Build architecture path

The top-level wrapper includes
`CoreOS/ReleaseControl/Common.make`. The accepted
`CoreOSMakefiles-63` path:

- derives `CC_Archs = $(RC_ARCHS:%=-arch %)`;
- folds those flags into `CFLAGS` and `LDFLAGS` through
  `Standard/Implicit.make`;
- exports those variables through `$(Environment)`.

The SWIG wrapper invokes configure as
`$(Environment) $(SRCROOT)/swig/configure ...`, so the selected PowerPC
compiler/linker flags reach the configure probes and subsequent make.

SWIG's bundled Autoconf helpers retain Darwin PowerPC recognition:
`config.guess` maps a Darwin `powerpc` processor to
`powerpc-apple-darwin...`, and `config.sub` accepts both `powerpc` and
`powerpc64` machine names. The package's Darwin configure cases are generic
`*-*-darwin*` cases rather than Intel-only branches.

The actual compiler implementation under `swig/Source` contains no
`__i386__`, `__x86_64__`, `__ppc__`, `__ppc64__`, PowerPC-specific
source branch, or byte-order selector.

Apple's two local source patches only redirect generated output into the build
tree and suppress Automake/configure regeneration. Neither changes
architecture selection.

## Acceptance

Mutation: **none**. The exact Apple 10.6.8 source is accepted unchanged for
the PowerPC working tree.

This is static source/build-policy validation only. It does not claim a
successful SWIG build, generated wrapper correctness for every target
language, or PowerPC runtime validation. No compilation is performed on
powerpc-darwin.org.
