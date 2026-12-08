# pcre-4.2: reviewed unchanged PowerPC Snow source

Apple's annotated `pcre-4.2` tag object is `564cab34c58d9bb4d5be24f4280e64dd09d7f3a5`, resolving to `de3eee869861134199bae3f13beac0093ece00e6`.

Snow uses `pcre-4.1` through 10.6.2 and `pcre-4.2` from 10.6.3 through 10.6.8. The pristine and active 10.6.8 trees are identical at `5fecf72261e32a5dc482e153e3b2244a0651889f`.

The Apple wrapper includes `Common.make`, so XBS `RC_ARCHS` become compiler `-arch` flags through the shared makefiles; there is no local Intel-only architecture override. The packaged PCRE 7.9 source recognises PowerPC/PowerPC64 Darwin.

PCRE 7.9 is explicitly cross-endian-aware. `pcre_try_flipped.c`, `pcre_exec.c`, and `pcre_dfa_exec.c` detect patterns compiled on a host of opposite endianness and flip compiled header fields; `pcre_printint.src` likewise handles integers in either byte order. Documentation records precompiled-pattern transfer between opposite-endian hosts.

Pinned blobs: `Makefile` `98b4f745ebece1afdc5c7a21b1c438080f2166a4`; `pcre-7.9.tar.bz2` `9dd36842d45411ab5c5d9ad0fac3c2c0a6552a55`; `files/Makefile.in.diff` `060cf9309dba71463b62c8461f49300433ebc7e5`.

Mutation: **none**. Static source/package/build-policy/endian review only; no compilation or regex execution.
