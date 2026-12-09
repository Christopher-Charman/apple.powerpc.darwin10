# usertemplate-71: reviewed unchanged PowerPC Snow source

Acceptance source base: canonical `PowerPC` commit
`56bcc4137207075c216963b05f8ede2ff784caa5` after merged PR #393.
This review branch also carries the post-`top-67` documentation synchronization
prepared by PR #394.

The active and pristine Apple 10.6.8 `usertemplate-71` trees are byte-identical
at `691c0322371442f6a458d9a10c218ca5761a1633`.

## Payload and build path

This component is not a compiled executable or library. Its recursive tree is
made up of the installation makefile plus user-template assets: localized
directory markers, plists, font collections, HTML, JPEG images and PDF
documents. There is no C, C++, Objective-C or assembly source.

The makefile includes `pb_makefiles/platform.make`, creates
`/System/Library/User Template`, copies the source payload with `ditto`,
sets ownership/permissions, applies Finder extension attributes to the two
PDFs, creates the iChat Icons symlink, and removes the makefile from the
installed template. It contains no compiler invocation, `ARCHS`, `CFLAGS`,
`LDFLAGS`, Xcode target or architecture-specific install branch.

The package therefore has no CPU-specific build product whose architecture
requires restoration.

## Release lineage

Mac OS X 10.5.8 uses `usertemplate-66`; every Snow Leopard manifest from
10.6 through 10.6.8 uses `usertemplate-71`. This is product lineage, not
byte-identical Leopard source precedent.

## Acceptance

Mutation: **none**. The exact Apple 10.6.8 source is accepted unchanged for
the PowerPC working tree.

This is static source/install-policy validation only. It does not claim
successful image installation, user-account creation, Finder metadata
application, permission correctness on a booted system, localized template
behavior or G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
