# netinfo-382: reviewed unchanged PowerPC source

Apple's annotated `netinfo-382` tag object is
`f41f06df37ea369e1b458b1a3b30a9c215273927` and resolves to commit
`7e823e9df0fe998afab77ac863f1211b727838d2`. Every Snow Leopard release
manifest from 10.6 through 10.6.8 uses this same tag.

The pristine 10.6.8 and active PowerPC trees are identical at
`97135a93e5058f19427b31f1ae01937c9e849086`.

## Legacy Project Builder architecture path

NetInfo uses Apple's Project Builder makefiles rather than a modern Xcode
project. Its top-level aggregate Makefile
(`310f185fbb06cce3eeca6a1d2b62be87a8537b6b`) and framework Makefile
(`a24260c3d86625ae72f546af1bd42185019e135c`) both route through
`$(MAKEFILEPATH)/pb_makefiles`.

The exact Snow `pb_makefiles-1001/common.make` blob
`e5cbcb6580f190ba879a976fc8681dca066bad8a` establishes the architecture
contract:

- if `RC_ARCHS` is not supplied it defaults to the host `ARCH`;
- `TARGET_ARCHS = $(RC_ARCHS)`;
- object files are expanded per `ADJUSTED_TARGET_ARCHS`;
- build banners explicitly identify the architecture set being built.

NetInfo's own preamble/project files do not override that selection with an
Intel-only architecture.

## Big-endian persistent representation

The common data/store layer is explicitly endian-aware. `common/dsdata.c`
(blob `b509ec7d7d916189754f75d7d79dab6db09af4ea`) has
`__BIG_ENDIAN__` branches for 64-bit conversion and uses
`htonl`/`htons`/`ntohl`/`ntohs` for serialized scalar values.
`common/dsstore.c`
(`99294f99bc36b24dba6d0953fb115ffd033e14f3`) likewise converts store
metadata fields with network-byte-order primitives.

This is therefore not a little-endian-only data format on a PowerPC host.

## Acceptance

Mutation: **none**. The exact Snow source is accepted as the PowerPC working
source.

This is static source/build-policy/persistent-representation review only. It
does not claim compilation, framework loading, NetInfo service execution,
database mutation or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
