# portmap-39: reviewed unchanged PowerPC Snow source

Apple's annotated `portmap-39` tag object is `b8b6919b34a56fd3e672488c9a52c39e8ed20d18`, resolving to `79dfb0cf81af65f3040b6555b71e5e26ee7a4c24`. Every Snow Leopard manifest uses this tag.

The pristine and active trees are identical at `e1e510db6a42f0694a26a88e72d8de7c89a714a0`.

The project uses `BSDCommon.make` without local `ARCHS`/`VALID_ARCHS` narrowing or CPU-specific source selectors. RPC/socket port fields use `htons` and `ntohs`, while RPC/XDR handles canonical network representation.

Pinned `Makefile`: `c6eb20ddf1770f2755015d8a855cf4559314baa8`.

Mutation: **none**. Static source/build-policy/network-order review only; no compilation, daemon or network execution.
