# pb_makefiles-1001: reviewed unchanged PowerPC Snow source

Apple's annotated `pb_makefiles-1001` tag object is `6d189727d3dbbed156b477beeab307f712846040`, resolving to `058e5fffd4597ba2c4180d18e4084bba98f81978`. Every Snow Leopard manifest from 10.6 through 10.6.8 uses this tag.

The pristine and active trees are identical at `9659e2f3d6037e88d4cb590a2cb7d420a28942b1`.

This component is architecture infrastructure. `common.make` defaults `RC_ARCHS` to the host architecture and assigns `TARGET_ARCHS = $(RC_ARCHS)`. `flags.make` derives `-arch` flags from `RC_ARCHS` and the adjusted target set. `implicitrules.make` compiles each `CURRENT_ARCH` with `-arch $(CURRENT_ARCH)`, then uses `lipo -create` when multiple target architectures are present. `recursion.make` permits explicit include/exclude filtering but does not impose an Intel-only default.

Pinned blobs: `common.make` `e5cbcb6580f190ba879a976fc8681dca066bad8a`; `flags.make` `f8998673b6aecfdfe8da7382ec8a995b0f3fe689`; `implicitrules.make` `3ddce1507499e6523ec33ff6475e437b4da2584c`; `recursion.make` `ccc8fbee82b963e0fe30a1b1a7c6307929318a24`.

Mutation: **none**. Static build-policy/source review only; no compilation was performed.
