# misc_cmds-27: reviewed unchanged PowerPC source

Apple's annotated `misc_cmds-27` tag object is
`f3fd4c91e7d33c07c44f92ad7225904006dc2c86` and resolves to
`b9d59ab3d5c1e0dab0cd009bb4a387c0639289ec`. Every Snow Leopard manifest
uses this tag. Release and active tree are identical:
`2d43e5d298ccde7bb72df17fb2ea9d29c2909281`.

The aggregate contains `calendar`, `leave`, `ncal`, `tsort`, and
`units`. The top-level build uses CoreOS `Standard.make`; each utility
uses `bsd.prog.mk`. No component-local `ARCHS`/`VALID_ARCHS` override
or `__i386__`/`__x86_64__`/`__ppc__` source selector is present.

Pinned Makefile blobs:
- top: `49ea755dadc0d6d2ffd790fd72160a456c026b81`
- calendar: `0c55f0d660bc3e6627adf92944ff3250fd3db2ed`
- leave: `aa699524361ae6290b399689a297b1081e29892a`
- ncal: `196ee997e6f1d3e1ab50ab3f5e0bb0a941383625`
- tsort: `be0c4f416905e10dcf002d202af14c36abe58ec9`
- units: `d1cfcb4705c81585fc592097031124ab3861293a`

Mutation: **none**. Static source/build-policy review only; no compilation or
runtime command execution was performed.
