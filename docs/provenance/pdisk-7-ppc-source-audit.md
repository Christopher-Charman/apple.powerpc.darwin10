# pdisk-7: reviewed unchanged PowerPC Snow source

Apple's annotated `pdisk-7` tag object is `e6395d2edb378eb49ef6de0730233425d834f07c`, resolving to `47f400f920da0dfb34d6eaac170d0442f3e8f671`. Every Snow Leopard manifest uses this tag.

The pristine and active trees are identical at `e3d3fc41c546d7bcca3840b248e3a1bbfb7fb140`.

The source is explicitly PowerPC-era APM tooling: `pdisk.h` defines the boot partition processor ID as `powerpc`. On Apple hosts `convert.c` includes `<machine/endian.h>` and reverses 16/32-bit APM/DPME fields only when `BYTE_ORDER == LITTLE_ENDIAN`; on big-endian PPC the on-disk representation is already native. `bitfield.h` documents the different big/little-endian bitfield layouts.

The Xcode project contains no `ARCHS` or `VALID_ARCHS` narrowing, so the requested XBS architecture is not replaced by an Intel-only target list.

Pinned blobs: `convert.h` `9423435d34c6e1d9ba60a7b02ae53b2cfc9b0d97`; `convert.c` `e4694d9821e432a131f164baa013bfd4b002e526`; `bitfield.h` `5086f6b7906b9e74210ce997106d78bb6918c501`; `pdisk.xcodeproj/project.pbxproj` `8b812f01d66844fd5f447bca8eaa843196de0498`.

Mutation: **none**. Static source/build-policy/endian review only; no compilation or disk modification.
