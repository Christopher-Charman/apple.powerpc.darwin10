# patch_cmds-11.1: reviewed unchanged PowerPC Snow source

Apple's annotated `patch_cmds-11.1` tag object is `0455f10ac12a01fa21ea104fe513bbfa04b5299f`, resolving to `2d7dd205973ccbfe433ab42101af1106c88e0840`.

Snow uses `patch_cmds-11` through 10.6.7 and `patch_cmds-11.1` in 10.6.8. The pristine and active 10.6.8 trees are identical at `a491e8396eddf283363ee1d6696ba2b1247df822`.

The wrapper includes Apple's `GNUSource.make` with no local `ARCHS` or `VALID_ARCHS` restriction. Patch configures native `off_t` and `size_t`; line/file positions use `off_t`. The 11→11.1 update is one commit changing only `patch/pch.c`, adding rejection of `..` path components using `size_t` and string operations; it does not change architecture selection.

Pinned blobs: `Makefile` `87fd01673b6098795dd0c22b480ada9ba1632a67`; `patch/configure.ac` `a37a3a9d6c376387e632eb64ec4e511aba3aa0b2`; `patch/common.h` `1646bf1cc52c1caa3f5f6ce394e6bbc7aff2b500`; `patch/pch.c` `b940734775b72685cd7a63a844ab648dde03a750`.

Mutation: **none**. Static source/build-policy review only; no compilation or command execution.
