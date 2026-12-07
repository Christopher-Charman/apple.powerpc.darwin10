# memcached-6: reviewed unchanged PowerPC source

Apple's annotated `memcached-6` tag object is
`801d68122897d2b5349493bd50d014128c003548` and resolves to
`9c589414fc21fd4c25c6561dafdf7d6c439e2742`. All Snow Leopard manifests
use this tag.

Release and active tree are identical:
`01e06bf543674c5e320a5ba4b595550a5cb3cc41`.

Pinned blobs:
- `Makefile`: `2daa5cc5841d5a322c29a9544f35824b71b7f4c4`
- `memcached-1.2.8.tar.gz`: `f7cd8680886cd54a0e8cc150a2579ec924144f48`

The Makefile delegates architecture to Apple's `GNUSource.make` and adds no
`ARCHS`, `VALID_ARCHS`, Intel-only or PPC-excluding selector.

Static inspection of the packaged 1.2.8 source establishes an explicit
big-endian path. `configure.ac` defines an endianness probe, setting
`ENDIAN_BIG` on big-endian hosts and `ENDIAN_LITTLE` otherwise.
`assoc.c` maps those results into `HASH_BIG_ENDIAN` /
`HASH_LITTLE_ENDIAN` and contains a dedicated big-endian hash
implementation. The bundled `config.guess` Darwin case preserves/falls back
to `powerpc`, while `config.sub` accepts `powerpc` and
`powerpc64`.

Mutation: **none**. This is static source/build-policy reconciliation only;
no compilation, linking, server startup, cache/network operation or runtime
validation was performed.
