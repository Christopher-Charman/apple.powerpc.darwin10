# webdavfs-293.2: cumulative PowerPC source acceptance

Acceptance source base: canonical `PowerPC` commit
`32e746924dfab711e069f7efb52b945b9b4e8a84` after merged PR #399.
This review branch also carries the post-`vim-44` documentation synchronization
prepared by PR #400.

The canonical working tree already contains the scoped NetFS PPC64
restoration merged by PR #146. This acceptance does **not** widen that patch.
It independently pins the complete current `webdavfs-293.2` state against
pristine Snow Leopard 10.6.8.

## Exact cumulative state

- pristine 10.6.8 tree:
  `08f072506c887565f1124dab9854c5a786ee74b6`
- active PowerPC tree:
  `9ca0e39bc4f8af84b6aecc14ff16e9e9dab0ca80`
- both trees contain 68 recursive entries including trees
- sole differing leaf:
  `webdavfs.xcodeproj/project.pbxproj`
- pristine project blob:
  `9dfa991f5fb8542f571dd458e73aef939ed28d4a`
- active project blob:
  `4a0fcb3ef4bb16bc365aa6f8da7dc45a74de0aa8`

The leaf delta remains exactly the four configuration-local changes recorded
by #146. Each changes:

`ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc";`

to:

`ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc ppc64";`

## Scope boundary retained

Only the Snow-specific `WebDAVPlugin` and its private `webdavlib`
dependency are widened to PPC64:

- two WebDAVPlugin configurations;
- two webdavlib configurations.

The plugin already declares
`VALID_ARCHS = "ppc64 i386 ppc x86_64"`. It links
`libwebdavlib.a` and has a PBX target dependency on `webdavlib`, so the
library must expose the matching PPC64 slice.

The older WebDAV executable, filesystem bundle, KEXT, agent and UI targets
remain unchanged. PR #146 deliberately did not infer PPC64 support for those
legacy targets because Leopard provides only PPC32 precedent there.

The affected `WebDAV_Mount.c` and `webdavlib.c` sources remain free of
PowerPC-vs-Intel implementation branches. The reviewed width-sensitive uses
remain normal `size_t`, `CFIndex` and system API types rather than
32-bit pointer encodings.

## Release lineage

Mac OS X 10.5.8 uses `webdavfs-252.8`. Snow progresses through
`webdavfs-291`, `webdavfs-293`, `webdavfs-293.1` and finally
`webdavfs-293.2` in 10.6.7–10.6.8. The PPC64 restoration is therefore
specific to the final Snow NetFS/plugin architecture evidence rather than a
claim of byte-identical Leopard source.

## Acceptance

The existing #146 restoration is accepted as the complete cumulative
PowerPC working state for `webdavfs-293.2`. Historical patch/provenance are
bound to this independent acceptance. No additional WebDAV source mutation is
introduced here.

This is static source/build-setting validation only. It does not claim
successful compilation, linking, NetFS plugin loading, WebDAV mounts,
authentication/network behavior, Finder integration, image integration or
G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
