# text_cmds-71: reviewed unchanged PowerPC Snow source

Acceptance source base: canonical `PowerPC` commit
`bc261f7bf597776d2c92873f9e6e3f108b0589df` after merged PR #387.
The review branch also carries the documentation synchronization prepared by
PR #388; no text_cmds source mutation is introduced here.

The active and pristine Apple 10.6.8 `text_cmds-71` trees are byte-identical
at `b7b42dae97abbb5021472fdc6abb38b800527090`.

## Release lineage

Apple's manifests select:

- 10.5.1–10.5.2: `text_cmds-68`
- 10.5.3–10.5.8: `text_cmds-69`
- every 10.6 through 10.6.8 manifest: `text_cmds-71`

This establishes a stable Snow source package while preserving the fact that
Leopard used earlier package revisions.

## Build architecture path

The top-level project and all 33 built command subprojects inherit
`CoreOS/ReleaseControl/BSDCommon.make`. `BSDCommon.make` includes the
accepted `ReleaseControl/Common.make`, whose compiler architecture flags are
derived from `RC_ARCHS` as `CC_Archs = $(RC_ARCHS:%=-arch %)`. The BSD
rules compile with the style-specific `CFLAGS` and link with the
style-specific `LDFLAGS`, so no command subproject bypasses the XBS
architecture selection.

The normal desktop build conditionally adds `md5`; its Makefile follows the
same BSDCommon path.

## Source architecture and endian review

No PowerPC-vs-Intel implementation selector was found in the command source.
The sole Intel-named conditional identified by the repository source search is
the historical AIX PS/2 `_AIX && _I386` block in `sort/system.h`, which
only defines AIX block-size accounting and is unrelated to Darwin.

The `sort` target explicitly compiles with `-DHAVE_CONFIG_H -I.`. Its
checked-in `sort/config.h` defines:

`WORDS_BIGENDIAN 1`

with the accompanying generated-config description for most-significant-byte
first processors. That value is correct for PowerPC and is therefore positive
PowerPC evidence, not a setting to remove. No competing little-endian Darwin
configuration is selected by the Snow build.

No architecture-specific assembly source is present in the component.

## Acceptance

Mutation: **none**. The exact Apple 10.6.8 source is accepted unchanged for
the PowerPC working tree.

This is static source/build-policy validation only. It does not claim
successful utility compilation, command behavior, locale behavior, OpenSSL
integration for `md5`, install-image integration or G4/G5 runtime
validation.

No compilation is performed on PowerPC-Darwin.org.
