# lukemftp-12: reviewed unchanged PowerPC source

## Source identity

Apple's annotated `lukemftp-12` tag object is
`51c2b2d0519f92297a93b5334edb3e7df7cf0353` and resolves to
`15de1a25044e6b36ff0f71c39a86d3ad5d70a89f`. Every Snow Leopard manifest
from 10.6 through 10.6.8 names this same tag.

The pristine and active trees are identical:

```
src/releases/10.6.8/lukemftp-12  a3c5bc99f21e54829a8441a91954ae39005dcc45
src/powerpc/lukemftp-12           a3c5bc99f21e54829a8441a91954ae39005dcc45
```

Pinned Apple/public blobs:

- `Makefile`: `e9849cd83e32a5b0207c52579ada01818e7a5cd9`
- `tnftp/build-aux/config.guess`: `2e875813fe459be3f3b741314258e1a51df48d1b`
- `tnftp/build-aux/config.sub`: `1761d8bdf6307c02067b3581e183ba2fdef7e1fa`
- `tnftp/src/progressbar.h`: `22b67637e042c9e5c1ae165a6bb76c9e62fbb914`
- `tnftp/src/ftp.c`: `6fb4f4210e54e4ab5bd37af46fb10659c44acdcf`
- `patches/PR-4074918.ftp.c.patch`: `f7104fe4983732ddfd8e63826a09e8a90c3d1be7`
- `patches/configure.patch`: `df0b9ffceb1db907b0fc620fc6704fa1b92d2b0d`

## Architecture review

The Apple wrapper uses the standard CoreOS GNU source path and does not
replace the architecture selection with an Intel-only target.

The embedded configure source has no `AC_C_BIGENDIAN`,
`AC_CHECK_SIZEOF`, `WORDS_BIGENDIAN` or `SIZEOF_*` build result. The
2007 GNU `config.guess` Darwin case uses the kernel processor identity and
maps an unknown Darwin processor fallback to `powerpc`; `config.sub`
accepts both `powerpc` and `powerpc64` families and Darwin OS suffixes.

FTP protocol integer serialization is byte-order safe: the IPv4 address and
port construction paths use `htonl` and `htons`, and the bundled
`inet_pton` compatibility implementation converts IPv4 values with
`htonl`.

Apple applies three patches:

- manual-page installation path correction;
- PR-4074918 Xsan destination-file preallocation;
- use of an up-to-date system libedit when available.

The Xsan patch assigns `fst.fst_length = filesize - restart_point`.
`filesize` and `restart_point` are existing `off_t` transfer-state
values, so this patch does not introduce a fixed 32-bit x86-sized arithmetic
path.

## Upstream change context

`lukemftp-11 → lukemftp-12` is one Apple repository commit and upgrades the
embedded tnftp snapshot from 2005-06-25 to 2007-08-06. The resulting source is
the exact Snow baseline used across every 10.6.x release; static review finds
no architecture filter or endian/word-size generated policy that requires a
PowerPC fork.

## Acceptance

Mutation: **none**. This is static source/build-policy reconciliation only.
It does not claim successful compilation, FTP transfer, DNS/network behavior,
Xsan operation or runtime execution.

No compilation is performed on PowerPC-Darwin.org.
