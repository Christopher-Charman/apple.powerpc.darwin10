# neon-11.1: reviewed unchanged PowerPC source

Apple's annotated `neon-11.1` tag object is
`79d6af2d479e5ba0debaafee62d208ac80fea70f` and resolves to
`4613521debb08701ca30e043728d405daeecd7bd`.

Snow Leopard uses `neon-11` from 10.6 through 10.6.4, then
`neon-11.1` from 10.6.5 through 10.6.8. The exact 10.6.8 release and
active PowerPC trees are identical at
`0d1ee793108c0504e06a7cc2ada0d2155dd534c7`.

## Architecture/width handling

The Snow Makefile
(`03db085bab51a8c608dc2e69faabbb3452876847`) passes
`CFLAGS="$(RC_CFLAGS) $(CC_Debug) $(CC_Optimize)"` directly to configure.
It therefore consumes the XBS-selected architecture flags rather than
substituting an Intel-only set.

Apple also carries a targeted generated-config correction in
`files/fix_config.h.ed`
(`4b51074ee94724d6a4989e8fa6ce7df34a415706`):

```
#ifdef __LP64__
#define SIZEOF_LONG 8
#else
#define SIZEOF_LONG 4
#endif
```

That converts configure's architecture-sensitive `SIZEOF_LONG` result into
a compile-time selection suitable for universal/architecture-specific builds.
The wrapper later strips `-arch` flags only from installed
`neon-config`/pkg-config metadata; it does not remove them from the actual
library build.

## Endian/platform handling

The packaged `neon-0.28.6.tar.gz` blob is
`d72c8ff91a0b739077f05428e326362d0815f8dd`. Its GNU platform helpers
recognise PowerPC/PowerPC64 and Darwin, including Darwin's unknown-processor
fallback to `powerpc`.

The source uses autoconf endian detection and generated
`WORDS_BIGENDIAN` handling. MD5 conversion and XML parser byte-order paths
explicitly branch on big endian, and the project's NEWS records prior fixes
for big-endian/64-bit platforms. This is not an Intel-byte-order-only source
tree.

## Acceptance

Mutation: **none**. The exact Snow source is accepted as the PowerPC working
source.

This is static source/build-policy/width/endian review only. It does not
claim successful compilation, shared-library generation, WebDAV/TLS
operation, or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
