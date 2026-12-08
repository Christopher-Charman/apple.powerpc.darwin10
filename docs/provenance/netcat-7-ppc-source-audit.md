# netcat-7: reviewed unchanged PowerPC source

Apple's annotated `netcat-7` tag object is
`fe87de8b0c616ff2e5ef219738da99515adc730a` and resolves to commit
`514f78b29ac355ff3797df4f918321987888fd0c`. Every Snow Leopard release
manifest from 10.6 through 10.6.8 uses this same tag.

The pristine 10.6.8 and active PowerPC trees are identical at
`b4ab9cece5ee845913a9ed97a0fb8732003fb3a2`.

## Build architecture

The Apple wrapper `GNUmakefile`
(`b60eb5ae71accda1b72763b4ab8e2c4dea9e2f2f`) includes
`CoreOS/ReleaseControl/BSD.make`.

The exact Snow CoreOS makefiles establish the architecture path:

- `BSD.make` (`84f5007b3a982f2f9d149bf0e1c70df17dace0c0`) includes
  `Common.make` and exports `ARCH_FLAGS="$(CC_Archs)"`;
- `Common.make` (`0c5fda20e757bd6ca92d9d7487a0356bd59dbcd8`) derives
  `CC_Archs = $(RC_ARCHS:%=-arch %)`.

The component-local BSD Makefile
(`150f8295bde0f2b675863005cba8fdad28602e60`) contains no architecture
override and simply builds `netcat.c atomicio.c socks.c` through
`bsd.prog.mk`.

## CPU/endian review

Static source search finds no `__i386__`, `__x86_64__`, `__ppc__`, or
PowerPC-specific implementation branch. Network port handling uses standard
network-byte-order conversion, including `ntohs` in both the main netcat
and SOCKS paths.

Pinned source blobs:

- `netcat.c`: `afec2d7c004ce01fd95c8251a8ef34710cd9ce94`
- `socks.c`: `de61439400de41c4accfedbd3edb1cb7f4701430`

Those blobs and both Makefiles match Apple's public `netcat-7` tag exactly.

## Acceptance

Mutation: **none**. The exact Snow source is accepted as the PowerPC working
source.

This is static source/build-policy/network-representation review only. It
does not claim compilation, socket connection, proxy operation or runtime
validation.

No compilation is performed on PowerPC-Darwin.org.
