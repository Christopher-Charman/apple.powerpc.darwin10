# perl-63: reviewed unchanged PowerPC Snow source

Apple's annotated `perl-63` tag object is `ab8975a4d1150bd7c2439eb15a3a66249170ec32`, resolving to `3e8516707574e39d4dda8e171bfa6db3f1c6f7f4`. Every Snow Leopard manifest uses this tag.

The pristine and active trees are identical at `2db838eed17104dcc2098c66ac793a88bc442402`.

The top wrapper exports `RC_CFLAGS = $(foreach A,$(RC_ARCHS),-arch $(A))` and passes `RC_ARCHS` into both bundled Perl versions. Perl 5.10 derives extension `ARCHFLAGS` from the complete selected `RC_ARCHS` set. Perl 5.8 is intentionally narrower: extension `ARCHFLAGS` omit 64-bit architecture names and `fixup64` removes `ppc64` and `x86_64` slices from `a2p`, `perl`, and the versioned 5.8 interpreter. That is a legacy interpreter compatibility boundary, not a PPC exclusion: 5.8 still carries explicit `__ppc__` / `__ppc64__` config handling and its Apple documentation describes PowerPC extension architecture flags.

The top-level `ar.sh` is itself universal-aware: it enumerates fat archive architectures, thins each with `lipo`, runs `ar`, then recreates universal object/archive content.

Pinned blobs: top `Makefile` `8f42154ef6345cc8b3a01981e8570bb0739b336f`; `ar.sh` `1319c0d40b5447273d91bffd153a6269e4257644`; 5.10 GNUmakefile `8c377689f4bc151378a724172a841046e3b2d86a`; 5.8 GNUmakefile `b8499dc5d33ebb987b2edc79b074475be9a7b6e6`; 5.8 config fix `f993b9f937ebfac530385dbf94a11c577176bbbf`.

Mutation: **none**. Acceptance preserves the selective 5.8 32-bit compatibility policy while retaining the Snow PowerPC build path. Static source/build-policy review only; no compilation or Perl/XS execution.
