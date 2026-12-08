# postfix-197.7: reviewed unchanged PowerPC Snow source

Apple's annotated `postfix-197.7` tag object is `f360f7ede6129985fb794914aa53094a425e9208`, resolving to `ded86a9cd5c49385709fe4987466d92ae8036db4`.

Snow progresses from `postfix-197` (10.6–10.6.1), to `197.1` in 10.6.2, then `197.7` from 10.6.3 through 10.6.8. The pristine and active final trees are identical at `0c34bfc467eb3547b534416a9808a79af38133ec`.

Apple's wrapper sets `CFLAGS=-mdynamic-no-pic -Os $(RC_CFLAGS)` and passes those flags into upstream Postfix's `makefiles OPT=...` generation, so XBS architecture flags reach all generated Postfix compile rules. The wrapper contains no Intel-only `ARCHS` or `VALID_ARCHS` selection.

Postfix protocol/network code is host-endian-independent. IPv4 address/mask paths use `htonl`/`ntohl`; Milter framing explicitly documents that protocol “long” and “short” are network data types and uses `htonl`/`ntohl` around packet lengths. Static source search finds no `__i386__`, `__x86_64__`, or `__ppc__` implementation split in the upstream tree.

Pinned blobs: `Makefile` `8c6a972d5629c34dc378702b80f4c22da60eac3b`; `postfix/src/milter/milter8.c` `4a3abb96d849f7628d8e30054a3b17f82b6f6b4e`; `postfix/src/global/mynetworks.c` `f2b9d5c228d3e3eb2c6d3969f5e6e2f821aa65f6`.

Mutation: **none**. Static source/build-policy/network-order review only; no compilation, mail delivery, daemon or network execution.
