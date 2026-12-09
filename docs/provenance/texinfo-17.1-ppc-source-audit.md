# texinfo-17.1: reviewed unchanged PowerPC Snow source

Acceptance base: canonical `PowerPC` commit
`d561d309587b3428b6c389ecf0a771a4d6adac5a` after merged PR #386.

The active and pristine Apple 10.6.8 `texinfo-17.1` trees are byte-identical
at `cdbc8505978ada797a6f516985bea6c995737be9`. No PowerPC working-tree
mutation is introduced by this acceptance.

## Package lineage and archive provenance

Leopard 10.5.x manifests select `texinfo-17`; Snow 10.6.x manifests select
`texinfo-17.1`. Both are Apple packaging of GNU texinfo 4.8, but this audit
does not claim the Apple package tags are byte-identical.

The `texinfo-17.1` plist declares upstream GNU 4.8 MD5
`6ba369bbfe4afaa56122e65b3ee3a68c`. The archive actually stored in the
Apple source package is 1,474,304 bytes with MD5
`5060eb9af4b50ae138454eb8e682fd7d`.

An independent immutable-source comparison on 9 December 2026 downloaded the
GNU 4.8 archive from ftp.gnu.org (1,521,822 bytes, matching the plist MD5) and
compared its extracted payload with the repository archive. Both contained
387 files; the only differing path was `info/info.c`. Apple's archived copy
adds:

`if (errstr != NULL) xexit(1);`

before the normal successful exit. That changes error exit status only and is
not CPU-, ABI-, endian- or alignment-specific. The checksum divergence is
therefore recorded explicitly rather than being mistaken for archive
corruption or silently treated as the pristine upstream tarball.

## Apple patch set

The wrapper then applies three explicit patches:

- `4832842-html.c.patch`: reorders bounds checks before indexing;
- `4808658-texindex.c.patch`: fixes pointer reconstruction after realloc;
- `texindex.patch`: hardens temporary-file creation against races.

None contains a PowerPC/Intel architecture selector.

## Build and architecture review

The Apple Makefile uses
`CoreOS/ReleaseControl/GNUSource.make`; the accepted CoreOSMakefiles path
derives compiler and linker `-arch` flags from `RC_ARCHS` and exports them
to configure/make through `CFLAGS` and `LDFLAGS`.

The archived GNU source itself retains generic PowerPC discovery:

- Darwin `config.guess` uses `uname -p` and explicitly falls back to
  `powerpc` when it reports `unknown`;
- `config.sub` accepts `powerpc` and `powerpc64` forms;
- the only explicit current Intel/PowerPC-style CPU conditional found in C/H
  source is gettext's glibc-only integer-divide SIGFPE heuristic. PowerPC
  follows its conservative generic `INTDIV0_RAISES_SIGFPE = 0` path.

## Acceptance

Mutation: **none**. The exact Apple 10.6.8 package, including its repacked
GNU archive and three Apple patches, is accepted unchanged for the PowerPC
working tree.

This is static source/build-policy validation only. It does not claim
successful compilation, info/makeinfo runtime behavior, locale behavior,
documentation generation, install-image integration or G4/G5 runtime
validation.

No compilation is performed on PowerPC-Darwin.org.
