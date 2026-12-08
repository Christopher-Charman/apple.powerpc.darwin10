# removefile-17: reviewed unchanged PowerPC Snow source

Apple's annotated `removefile-17` tag object is
`56d8d2c179176327155c742f8074f207be734012`, resolving to commit
`1af066d175f27625025dc3dcf46322cb719152f1`.

Every Snow Leopard manifest from 10.6 through 10.6.8 uses
`removefile-17`. The pristine and active trees are identical at
`e5faf2488b2b06dc496cf5685aa8565d43e18700`.

The project is a static library built through
`CoreOS/ReleaseControl/BSDCommon.make`, with no component-local
`ARCHS`, `VALID_ARCHS`, Intel-only, or PowerPC-only source selection.

Its public flags and arithmetic helpers use explicit 32/64-bit integer types.
File positions and byte counts that depend on host/file width use native
`off_t`; the private state records `file_size` and
`random_bytes_read` as `off_t`. Static source inspection finds no
component-specific byte-swap or host-endian binary representation.

Pinned blobs:

- `Makefile`: `1780f001647f469c5b5482c78f0447808853a6fd`
- `removefile_priv.h`: `ebd3b835d691baa3d3693cc41153489920d96950`
- `checkint.h`: `512a7563eb75e9fd887502d92c018d18fd9a3a5a`
- `removefile_sunlink.c`: `d93fc90abc3846b441141cce521880c3ca2c1c0f`

Mutation: **none**. Static source/build-policy/type-width review only; no
compilation, secure-unlink operation, filesystem mutation or runtime
validation was performed.

No compilation is performed on PowerPC-Darwin.org.
