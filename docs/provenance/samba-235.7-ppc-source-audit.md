# samba-235.7: reviewed unchanged PowerPC Snow source

Apple's annotated `samba-235.7` tag object is
`8af53cfbeb109b7f42a32c435b29999c2eeabc68`, resolving to commit
`b291a85933eba214fcc2eae8fbc9412038891f1d`. The exact Apple tree is
`140f872f1aa72438787010dc5e25ff95a0dfbc1f`.

The pristine 10.6.8 and active PowerPC trees are byte-identical at that exact
tree.

Apple's release progression is materially different across Leopard and Snow:
Leopard advances from `samba-187.1` through `samba-187.8`; Snow starts at
`samba-235`, then advances through `235.2`, `235.4`, `235.5`,
`235.6`, and finally `235.7` for 10.6.8. This audit therefore reviews the
actual Snow `235.7` tree rather than treating the Leopard branch as a source
substitute.

## Canonical Apple build architecture

The release build is explicitly per-architecture:

- top-level `Makefile` includes Apple's `GNUSource.make`;
- configure, build and install iterate `$(RC_ARCHS)`;
- compiler, assembler, linker and nm receive `-arch $$arch`;
- `XLATE_ARCH` translates `ppc` to Autoconf's `powerpc` spelling and
  `i386` to `i686`;
- configure receives `--host=<translated arch>-apple-darwin`;
- per-architecture install roots are merged with `merge-lipo`.

The developer helper `scripts/push-tree-to-server` has a Snow-era default of
`-arch i386 -arch x86_64` when no `ARCHS` is supplied. It is not invoked
by the canonical `Makefile`, `GNUSource.make`, `make.common`, or
`make.local`; it is a remote developer convenience script and is not the
release architecture policy.

## Endian, width and PowerPC boundary

Samba's `source/include/byteorder.h` documents that its SMB extraction and
storage macros are byte-order independent. Only i386 selects the unaligned
direct-load optimization (`CAREFUL_ALIGNMENT=0`). Every other architecture,
including PowerPC, takes the generic `CAREFUL_ALIGNMENT=1` byte/shift path;
the NMB reverse-order helpers are expressed through `SREV`/`IREV`.

The Autoconf source performs `AC_CHECK_SIZEOF` probes and `AC_C_BIGENDIAN`
rather than hard-coding an Intel data model. Apple's `config.site.leopard`
preloads run-test results for reproducible per-architecture cross builds but
contains no i386/x86_64/ppc architecture selector.

The source tree contains a `__powerpc__` case in
`samba_linux_quota.h`, but that header is consumed only under Linux/XFS
quota feature guards such as `HAVE_QUOTACTL_LINUX` and
`HAVE_LINUX_XFS_QUOTAS`; it is not the Darwin quota path.

No `.s`, `.S`, or `.asm` implementation is present in the Samba source
tree, so there is no hidden Intel-only assembly dispatch to replace.

## Patch nomenclature boundary

Apple's patch series includes `fix-wrong-arch-settings`, but its "arch"
means Samba's **remote-client classification**, not CPU architecture. The
patch preserves `RA_SAMBA`/`RA_CIFSFS` classifications and recognizes
UNIX-capable clients; it contains no compiler `-arch` flag.

The patch series also retains Darwin/cross-build adaptations including
`libiconv-cross-compile` and `configure-add-darwin-picflags`.

Pinned blobs:

- `Makefile`: `74737c84cff918d9d46aee44f668fe1d7a2cc79f`
- `GNUSource.make`: `bfc6c2624ff7a1e73726b122bc9af5d8a6c206a4`
- `make.common`: `91a27928ca13dd701beadf15b3fc2398c8cede45`
- `config.site.leopard`: `a08f63696d0406a41ffbb00ddefaa42088a457be`
- `patches/series`: `9dad1817a0a78ec8441c7718547520c79d95eb82`
- `patches/fix-wrong-arch-settings`: `06190f726af4a984cb2eba401b05471b341785bf`
- `scripts/push-tree-to-server`: `fe8bf1e8851c797b3531e2a682873a42544bbb26`
- `samba/source/include/byteorder.h`: `0eef55730662e97ccb831de6bb37bad00caeee61`
- `samba/source/configure.in`: `402cdc1719fe59901c572c73ddd843c5a931b0c1`

Mutation: **none**. Static build-policy/source/endian/network-protocol review
only; no Samba compilation, configure execution, daemon launch, SMB traffic,
directory-service interaction or runtime validation was performed.

No compilation is performed on PowerPC-Darwin.org.
