# msdosfs-168.2: reviewed unchanged PowerPC source

Apple's annotated `msdosfs-168.2` tag object is
`f20861e77061035630c20506ab20ab13cdf962cb` and resolves to commit
`a8ebd923e4be59def77892fc69131ef4854f4f28`.

Snow Leopard progresses from `msdosfs-163` (10.6–10.6.2), through
`msdosfs-167` (10.6.3–10.6.4), to `msdosfs-168.2`
(10.6.5–10.6.8). The exact 10.6.8 release and active PowerPC trees are
identical at `7c5f6e18fe3024c1b238d499b6c04b8d3b94db42`.

## Existing PowerPC build selection

The pristine Xcode project already makes PowerPC explicit. Its Development,
Deployment, and CodeCoverage PBXProject configurations each define:

```
ARCHS = (
    ppc,
    i386,
    x86_64,
);
```

No target-level `ARCHS` override replaces that project selection. The six
native products are `msdosfs.kext`, `mount_msdos`, `msdos.fs`,
`msdos.util`, `newfs_msdos`, and `fsck_msdos`.

Project blob:
`dc51b7704585853427884f0c0b98ebc6e13c1cfa`.

## Big-endian FAT representation

FAT disk structures are little-endian. The kernel source handles this
explicitly in `msdosfs.kextproj/msdosfs.kmodproj/bpb.h`
(blob `bd9757e0335ecac13957f9d99eb850cc96847462`).

On little-endian hosts the get/put macros can use native unaligned 16/32-bit
loads and stores. The alternate branch, used for big-endian processors,
assembles and stores each little-endian byte explicitly in
`getuint16`, `getuint32`, `putuint16`, and `putuint32`.
The filesystem implementation consistently uses those helpers for FAT/BPB
and directory-entry fields.

## 167 to 168.2 delta

`msdosfs-167` resolves to
`60716917f4efa291b244e9be4ecf196b6829d40a`; 168.2 is one commit ahead.
The changed files are:

- `Info-msdos_fs.plist`
- `Info-msdosfs_kext.plist`
- `msdosfs.kextproj/msdosfs.kmodproj/msdosfs_vnops.c`
- `msdosfs.xcodeproj/project.pbxproj`
- `newfs_msdos.tproj/newfs_msdos.c`

The vnode change reorders buffer invalidation around an error check. The
newfs change preserves the boot sector until the final write and adds
physical-sector handling. The project/plist changes advance module metadata.
None removes the existing `ppc` project architecture or replaces the
big-endian FAT accessors.

Pinned 168.2 blobs:
- project: `dc51b7704585853427884f0c0b98ebc6e13c1cfa`
- `bpb.h`: `bd9757e0335ecac13957f9d99eb850cc96847462`
- `msdosfs_vnops.c`: `7e5de18fdef4f0a8f876e52daf755d24eaac4aae`
- `newfs_msdos.c`: `9f75546d80308f5619c98209871580aaffccedd6`

## Acceptance

Mutation: **none**. The exact Snow source is accepted as the PowerPC working
source. This is static source/build-policy and representation review only.
It does not claim successful compilation, kext loading, filesystem mounting,
disk modification, fsck/newfs execution, or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
