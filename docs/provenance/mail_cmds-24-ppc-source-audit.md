# mail_cmds-24: reviewed unchanged PowerPC source

## Source identity

Apple's annotated `mail_cmds-24` tag object is
`7e120927c4aef3aa11257b9c149bc80d32a869d9` and resolves to commit
`6a98cbb2a2606622cd9944bdd647553dc02e322b`. Every Snow Leopard release
manifest from 10.6 through 10.6.8 names this tag.

The pristine and active trees are identical:

```
src/releases/10.6.8/mail_cmds-24  bda0c8c42da67ca67d4003bff8d1202adec784d2
src/powerpc/mail_cmds-24           bda0c8c42da67ca67d4003bff8d1202adec784d2
```

Pinned Apple/public blobs:

- `Makefile`: `127d0a79dd9b5d66a0db5242191807fd80978df5`
- `mail/Makefile`: `bd82ec4651a95bc47bd8b5fcb017e97d0697c90d`
- `mail/aux.c`: `f1a621fc4f2bf859d2b90c89154be20818eb905e`
- `mail/cmd1.c`: `a1f9d61673189cc1118548120b0ba7737cc6c49c`
- `mail/strlcpy.c`: `9de9d32a8950f105a82041856e5df8a9604dd02b`
- `comsat/comsat.c`: `62ac5d58086cd3d9c1698c2b62e036a18cfa0a12`

## Build-path review

The top-level project delegates to `biff`, `comsat`, `from`, `mail`
and `msgs`. Each command Makefile uses Apple's
`CoreOS/ReleaseControl/BSDCommon.make`; none contains a local `ARCHS` or
`VALID_ARCHS` override. Static source search likewise finds no
`__i386__`, `__x86_64__`, `__ppc__` or `powerpc` implementation
selector in the component.

The component therefore inherits the architecture selected by the XBS build
environment rather than narrowing it to Intel.

## 22 to 24 delta

`mail_cmds-22` resolves to
`a8e26b1251c5b241916fc4b4c0229e3db6b3f11b`. Version 24 is one commit
ahead. Most changes replace old PB.project/preamble/postamble metadata with
BSDCommon Makefiles and add the historical mail documentation.

The C-source changes are narrow:

- `mail/strlcpy.c` is added and uses `size_t`;
- `mail/aux.c` simplifies an increment after lowercasing a character;
- `mail/cmd1.c` changes one printed pointer expression to use
  `uintptr_t`.

These changes are not architecture-selection code and do not remove the
PowerPC source/build path.

## Acceptance

Mutation: **none**. The exact Snow source is accepted as the PowerPC working
source. This is static source/build-policy reconciliation only and does not
claim compilation, mail delivery, mailbox mutation or runtime execution.

No compilation is performed on PowerPC-Darwin.org.
