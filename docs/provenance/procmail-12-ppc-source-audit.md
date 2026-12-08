# procmail-12: reviewed unchanged PowerPC Snow source

Apple's annotated `procmail-12` tag object is
`9eb074d11c8978644c867300c13e0ea4ea2aa7e3` and resolves to commit
`3932f62cc5f1cca7441dd585c2e05e917b060a64`. Every Snow Leopard manifest
from 10.6 through 10.6.8 uses this tag.

The pristine and active trees are identical at
`960edda5ca22be7ee9e314e3360cb0c149b89084`.

Apple's wrapper includes `CoreOS/ReleaseControl/Common.make`, with no local
`ARCHS`, `VALID_ARCHS`, or CPU-specific source selection. The inherited
XBS `CFLAGS` therefore carry the requested architecture into the upstream
Procmail make.

The packaged Procmail 3.22 source uses native host types rather than frozen
Intel widths. Its autoconfiguration probes `off_t`, `size_t`, `pid_t`,
`time_t`, `mode_t`, `uid_t`, and `gid_t`; mailbox/file positions and
locking offsets use `off_t`, while allocation and buffer sizes use
`size_t`. Overflow-sensitive buffer code explicitly compares converted
`size_t` values.

Apple applies three patches for Makefile policy, recommendation behavior, and
PR-3076981. Static review finds no PPC exclusion or Intel-only architecture
selector in that patch stack.

Pinned blobs:
- `Makefile`: `9f3b01b89b7aca7995c780b96149f95447a1d9c1`
- `procmail-3.22.tar.gz`: `129bb44b27d0c8f69a4a23ab59adeb63e019e6c6`
- `patches/Makefile.1.diff`: `636f72fb54799c6585ba62db3752483ea448b873`
- `patches/recommend.c.diff`: `9eb0678172b26b2577e8efdd7cc4dd0581ba2876`
- `patches/PR-3076981.diff`: `b2e9ea904297c46a836ceb718d2b7f9442a26b96`

Mutation: **none**. Static source/package/build-policy/native-width review
only; no compilation, mailbox mutation, filtering, locking, or runtime
execution was performed on PowerPC-Darwin.org.
