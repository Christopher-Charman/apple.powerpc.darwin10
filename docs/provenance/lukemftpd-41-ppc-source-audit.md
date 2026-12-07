# lukemftpd-41: reviewed unchanged PowerPC source

## Source identity

Apple's annotated `lukemftpd-41` tag object is
`c0bfedc52244c0ff1003a70a59d154218e3cfd8a` and resolves to commit
`1d20201828456f1868a06e236995127f4c12abd7`. Every Snow Leopard release
manifest from 10.6 through 10.6.8 names `lukemftpd-41`.

The pristine Snow tree and active PowerPC copy are identical:

```
src/releases/10.6.8/lukemftpd-41  9600055f3d62fbf802b1cb6b7e1d009f448336bf
src/powerpc/lukemftpd-41           9600055f3d62fbf802b1cb6b7e1d009f448336bf
```

Pinned Apple/public blobs:

- `Makefile`: `14f06fd3a70e03b688713774669ad459ac9a54a5`
- `tnftpd/build-aux/config.guess`: `2e875813fe459be3f3b741314258e1a51df48d1b`
- `tnftpd/build-aux/config.sub`: `1761d8bdf6307c02067b3581e183ba2fdef7e1fa`
- `tnftpd/configure.ac`: `0fc0bc0e1dc31c246d5fdbe1df59778c4a27281c`
- `tnftpd/src/ftpd.c`: `4a000f546775619b12592b9c59bf69b9a6632807`
- `patches/PR-3285536+5920710.pamify.patch`: `03e258a73e691c8c203914232759c9bf8cbd9027`
- `patches/PR-5815072.ftpd.c.patch`: `5d3c600873e8a671f95e10b09ba58f554e456947`

## Architecture review

The project uses Apple's CoreOS GNU-source wrapper and an embedded tnftpd
snapshot. The generated configure source has no `AC_C_BIGENDIAN`,
`AC_CHECK_SIZEOF`, `WORDS_BIGENDIAN`, or `SIZEOF_*` architecture
result that could freeze Intel byte order or width into the Snow build.

The bundled GNU platform helpers are the same PowerPC-aware versions used by
`lukemftp-12`: Darwin processor detection preserves PowerPC, `config.sub`
accepts PowerPC/PowerPC64 families, and Darwin is a recognised OS suffix.

Network-order handling is architecture-neutral: ftpd assigns the data-source
port with `htons(port)`; the bundled `inet_pton` compatibility path uses
`htonl` for IPv4 values. File/transfer positions use `off_t`, including
the data connection and restart/file-position paths, rather than an
Intel-sized fixed integer.

Apple's applied patch stack changes PAM authentication, long usernames,
manual/config installation, directory traversal, environment setup, group
handling, and formatting/allocation robustness. Static review found no
PowerPC exclusion or Intel-specific source selector in that stack.

## Acceptance

Mutation: **none**. The exact Snow source is accepted as the PowerPC working
source. This is static source/build-policy reconciliation only; it does not
claim successful compilation, daemon startup, authentication, FTP transfer,
filesystem effects or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
