# IOATAPIProtocolTransport-251.0.1 source dependency boundary

## Objective

Close the source-facing dependency boundary for the accepted Snow Leopard PowerPC `IOATAPIProtocolTransport-251.0.1` and its bundled `ATAPILogger` target without fabricating source for Apple's closed Snow IOSCSI architecture-model provider.

## Transport bundle contract

The active transport KEXT is version 2.5.1 and declares:

- `com.apple.iokit.IOATAFamily >= 1.4.8f1`;
- `com.apple.iokit.IOSCSIArchitectureModelFamily >= 1.0.0`;
- Darwin KPI iokit/libkern/mach/bsd >= 9.0.0.

The canonical tree represents the open source portions of that contract with:

- `src/powerpc/IOATAFamily-251.0.1/`;
- `src/powerpc/xnu-1504.15.3/`.

The transport source's own debugging/timestamp headers are local to the component and are copied into Kernel.framework private-header locations only during deployment processing.

## IOSCSI provider boundary

The exact Snow source release inventory contains no `IOSCSIArchitectureModelFamily` project. The active transport and logger nonetheless consume the installed provider contract through `IOKit/scsi` interfaces. `ATAPILogger.xcodeproj` explicitly searches:

- `/System/Library/Frameworks/System.framework/PrivateHeaders`;
- `/System/Library/Frameworks/Kernel.framework/PrivateHeaders`.

The logger includes `IOSCSIArchitectureModelFamilyTimestamps.h` and `IOSCSIArchitectureModelFamilyDebugging.h`. Those headers are not supplied by an Apple 10.6.8 OSS release project in this repository. The Snow IOSCSI architecture-model family is therefore classified as a **closed Snow SDK/runtime provider interface**, not as a missing implementation to reconstruct from unrelated source.

This is a bounded closed-source dependency: it remains required by the transport KEXT's `OSBundleLibraries` contract and by the logger's private-header build interface.

## Logger source dependencies

The logger's direct PBX link dependency is `/usr/lib/libutil.dylib`. Canonical `libutil-21` contains and exports `reexec_to_match_kernel`; its accepted PPC source audit establishes that the helper derives CPU types dynamically and does not hard-code an x86-only architecture path.

The logger's `<sys/kdebug.h>` private interface is represented by canonical `xnu-1504.15.3/bsd/sys/kdebug.h`. The component-local ATAPI debugging/timestamp headers are present in the accepted IOATAPI source tree.

Therefore the prior open questions around `reexec_to_match_kernel` and `sys/kdebug.h` are source-closed. The remaining private IOSCSI headers are explicitly bounded to the installed Snow SDK/runtime provider.

## Build graph context

Apple's 10A432 DarwinBuild record covers the earlier `IOATAPIProtocolTransport-250.0.6` project and names `IOATAFamily`, `IOStorageFamily`, and `xnu` as source/header dependencies. The accepted 251.0.1 source preserves the same transport lineage while its KEXT metadata explicitly declares the IOSCSI runtime-provider dependency.

The main Xcode target depends on the nested `ATAPILogger` target, so a native build of `IOATAPIProtocolTransport` exercises both the KEXT and logger build paths, including the logger's private SDK headers and libutil link.

## Native qualification gate

`tools/native-ioatapi-251.0.1-ppc-build.sh` is the bounded next gate. On a Darwin 10 PowerPC host it builds only the `IOATAPIProtocolTransport` Deployment target as thin PPC and verifies both:

- `IOATAPIProtocolTransport.kext/Contents/MacOS/IOATAPIProtocolTransport`;
- the dependent `ATAPILogger` executable.

The gate records `file`, `lipo`, and checksum evidence. It does not install or load the KEXT, run ATAPILogger, enable or resize kdebug tracing, change sysctls, probe ATA/ATAPI hardware, issue SCSI commands, mount media, or perform storage I/O.

## Result

The open-source portion of the IOATAPI source graph is closed against canonical Snow IOATA, xnu, and libutil sources. The IOSCSI architecture-model family is explicitly classified as a closed Snow SDK/runtime provider interface rather than a recoverable 10.6.8 OSS project.

No additional IOATAPI implementation patch is justified by this review. Native compile/link and all runtime/hardware behavior remain later gates.
