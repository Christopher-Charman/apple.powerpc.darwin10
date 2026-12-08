# ntfs-65.5: reviewed unchanged PowerPC source

Apple's annotated `ntfs-65.5` tag object is
`56c224f2edaaaf490a79635a6e054e8c757054ef` and resolves to commit
`e3bc73000853d4630541e3cac89ae1c314aada49`.

The exact 10.6.8 release and active PowerPC trees are identical at
`8e3b091e75255e0a7be61c651e781393505a2b1f`.

## Snow release progression

- 10.6–10.6.1: `ntfs-64`
- 10.6.2: `ntfs-65.1`
- 10.6.3–10.6.4: `ntfs-65.2`
- 10.6.5–10.6.6: `ntfs-65.4`
- 10.6.7–10.6.8: `ntfs-65.5`

The final 65.4→65.5 update is one repository commit ahead of
`6a5f7b7a8806dd6df549e0140fefe165c04f0816` and changes seven paths:
`kext/Info.plist`, `kext/ntfs_dir.c`, `kext/ntfs_version.h`,
`kext/ntfs_vfsops.c`, `kext/ntfs_vnops.c`, `ntfs.fs/Info.plist`,
and the Xcode project. The Xcode-project delta only changes
`MODULE_VERSION = 3.3` to `3.4`; it does not alter architecture settings.

## Explicit PowerPC architecture selection

The final Xcode project blob is
`1a288a34b22f2e1a303cb1650744e7ec0b36baa6`, matching Apple's public tag.

Its project build configurations explicitly define:

```
ARCHS = "$(ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1)";
ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc";
```

The project also retains `GCC_MODEL_TUNING = G4` on native targets.
The four native products are `ntfs.kext`, `ntfs.util`, `ntfs.fs`, and
`mount_ntfs`.

## NTFS little-endian representation

NTFS disk structures are little-endian, and the Snow kext handles that
explicitly. `kext/ntfs_endian.h`
(blob `a87b57869fcfb9e4cbf8b8e924a371516fc793f8`) maps:

- `le16_to_cpu`, `le32_to_cpu`, `le64_to_cpu` to
  `OSSwapLittleToHostInt*`;
- `cpu_to_le16`, `cpu_to_le32`, `cpu_to_le64` to
  `OSSwapHostToLittleInt*`;
- constant conversions to the corresponding
  `OSSwapLittleToHostConstInt*` / `OSSwapHostToLittleConstInt*` forms.

The filesystem implementation uses these helpers pervasively for attribute,
MFT, runlist, index, journal, directory, security and volume fields. This is
an explicit big-endian-safe disk representation, not a native-host-order
assumption.

Pinned final Snow blobs include:

- `kext/ntfs_dir.c`: `477aa8e7fdcf28f0bab9d699e1f4049aa913b184`
- `kext/ntfs_vfsops.c`: `bf02598f15ea0f45fbf42f0e30dc5e74d5b0e372`
- `kext/ntfs_vnops.c`: `56171af9abc8b7fbcd304a89ee2300707535b9c3`

All match Apple's public `ntfs-65.5` tag.

## Acceptance

Mutation: **none**. The exact 10.6.8 Snow source is accepted as the PowerPC
working source.

This is static source/build-policy/disk-representation review only. It does
not claim successful compilation, kext loading, NTFS mounting, filesystem
mutation, utility execution, or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
