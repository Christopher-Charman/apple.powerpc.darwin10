# autofs-154 source dependency boundary

## Objective

Close the source-graph boundary left open by the earlier PowerPC architecture restoration for Apple's exact Snow Leopard `autofs-154`, without inventing source for private/closed Snow frameworks and without treating source availability as native compatibility.

## Direct project link interfaces

The accepted `autofs.xcode/project.pbxproj` has exactly four framework link interfaces across its native targets:

- `CoreFoundation.framework`
- `DirectoryService.framework`
- `SystemConfiguration.framework`
- `NetFS.framework`

No static library or dylib is attached through a PBX Frameworks build phase.

The first three have represented Snow source producers in the canonical tree:

- CoreFoundation: `src/powerpc/CF-550.43/`;
- DirectoryService: `src/powerpc/DirectoryService-621.12/`;
- SystemConfiguration: `src/powerpc/configd-293.8/`, whose accepted desktop source/dependency boundary and native PPC build gate were closed by PR #479.

`NetFS.framework` is different. It is referenced by the project as the absolute Snow system framework `/System/Library/Frameworks/NetFS.framework`, and `mount_url/mount_url.c` consumes `<NetFS/URLMount.h>`. No `NetFS` project appears in Apple's 10.6.8 first-party OSS release manifest or the repository's release inventory. Other Snow Apple OSS consumers such as webdavfs and smb likewise link/consume the framework rather than supplying its implementation.

Therefore NetFS is classified here as a **Snow SDK/runtime closed-framework compile/link interface**, not as a missing autofs implementation source.

## DarwinBuild dependency graph

Apple's 10A432 DarwinBuild record for `autofs = 154` separately names its build, header, library and static-library dependencies. Those entries resolve to Snow base-system projects/interfaces such as CF, DirectoryService, configd/SystemConfiguration, xnu, Libsystem, libutil, Security, launchd, libdispatch and the toolchain. The record does not name NetFS as an OSS build project, consistent with the framework boundary above.

This review does not convert every DarwinBuild dependency into a new source acceptance claim. It establishes that the direct autofs project link set has no unclassified recoverable implementation edge and that the remaining closed-framework dependency is explicit rather than silently missing.

## Native qualification gate

`tools/native-autofs-154-ppc-build.sh` is the bounded next gate. On a Darwin 10 PowerPC host it builds the aggregate `autofs` target in Release for thin PPC, then verifies the produced `autofs.kext` executable and the five userland tools:

- `mount_autofs`
- `mount_url`
- `automountd`
- `automount`
- `autofsd`

The gate records file/lipo/checksum evidence only. It does not install or load the KEXT, modify automount configuration, mount a filesystem, contact a directory/network service, or perform NetFS/NFS traffic.

The gate is added to the aggregate native PowerPC qualification suite, but no native result is claimed by this source-only change.

## Result

The autofs source/dependency boundary is closed for source reconciliation:

- implementation source remains the existing accepted `autofs-154` tree;
- direct open-source framework producers are represented;
- NetFS is an explicit closed Snow SDK/runtime boundary rather than a missing OSS project;
- native PPC compile/link remains the next acceptance gate;
- filesystem, automount, directory-service, NetFS/NFS and KEXT runtime behavior remain later system/runtime validation gates.
