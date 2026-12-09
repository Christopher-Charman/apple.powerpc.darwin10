# uucp-11: reviewed unchanged PowerPC Snow source

Acceptance source base: canonical `PowerPC` commit
`2267da18c2287ca04770885ac6388e6b719ca4d3` after merged PR #395.
This review branch also carries the post-`usertemplate-71` documentation
synchronization prepared by PR #396.

The active and pristine Apple 10.6.8 `uucp-11` trees are byte-identical at
`d73ef028df268cd81c5cac8e43a283763d140189`.

Apple packages GNU UUCP 1.07, with upstream source SHA-1
`e7c93c3aa6468f1b26dd4d9104dbbe8c2949e9ee`.

## Build architecture path

Apple's wrapper includes `CoreOS/ReleaseControl/GNUSource.make`.
The accepted `CoreOSMakefiles-63` path:

- derives `CC_Archs = $(RC_ARCHS:%=-arch %)`;
- folds those architecture flags into compiler and linker flags;
- exports `CFLAGS` and `LDFLAGS` through `$(Environment)`;
- invokes GNU configure through that environment and passes the same
  environment into make.

The uucp wrapper does not replace `RC_ARCHS`, `CFLAGS` or `LDFLAGS`.

## CPU and endian review

The Y protocol checksum has an optional inline-assembly rotation, but it is
enabled only for GNU C on `__i386__`. Every other architecture, including
PowerPC, selects the bundled pure-C `ROTATE` expression.

The same protocol explicitly serializes and deserializes its 16-bit
little-endian wire values with byte-indexed `FROMLITTLE` and `TOLITTLE`
macros. That path therefore does not depend on host byte order.

The only other identified i386-specific source conditional is scoped to an
AIX compatibility case, not Darwin. No x86_64-only implementation path or
PowerPC exclusion was found.

Apple's four local patches contain no PowerPC/Intel architecture selector,
`-arch` override or endian policy change.

## Release lineage

Every checked Leopard 10.5.1–10.5.8 manifest uses `uucp-10`. Every Snow
Leopard 10.6–10.6.8 manifest uses `uucp-11`. This is package lineage rather
than byte-identical Leopard source precedent.

## Acceptance

Mutation: **none**. The exact Apple 10.6.8 source is accepted unchanged for
the PowerPC working tree.

This is static source/build-policy validation only. It does not claim
successful compilation, setuid/install behavior, modem or serial transport,
UUCP protocol interoperability, launchd integration, image integration or
G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
