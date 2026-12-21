# AppleRAID-4.0.6 source dependency boundary

## Objective

Close the source-facing dependency boundary for the accepted Snow Leopard
PowerPC `AppleRAID-4.0.6` project after its architecture restoration, while
separating the base KEXT/user-library contracts from the closed framework used
only by Apple's `artest` diagnostic utility.

## Project target graph

The Apple project contains one aggregate target, `AppleRAID`, with three
dependencies:

- `AppleRAIDKext`;
- `AppleRAIDLib`;
- `artest`.

The KEXT and static user library have no nested target dependencies of their own.
The aggregate therefore gives a bounded build surface for all Apple-shipped
project targets without conflating their runtime roles.

## Kernel driver contract

`AppleRAID-Info.plist` declares `IOMedia` as the provider class and requires:

- `com.apple.iokit.IOStorageFamily >= 1.6`;
- Darwin KPI iokit/libkern/mach >= `10.0.0d1`.

Canonical `IOStorageFamily-116.1.41` reports bundle version `1.6.3` and
contains the `IOMedia` provider interface. Canonical `xnu-1504.15.3`
supplies the Darwin 10 KPI/kernel source boundary. The declared KEXT dependency
floors are therefore represented by accepted Snow source.

## User library contract

`AppleRAIDUserLib.c` consumes CoreFoundation, IOKit user APIs and IOStorage
headers. Canonical source providers are:

- `CF-550.43`;
- `IOKitUser-514.16.50`;
- `IOStorageFamily-116.1.41`;
- `xnu-1504.15.3` for Mach/system interfaces.

Apple's 10A432 DarwinBuild record for `AppleRAID = 4.0.6` independently names
CF, IOKitUser, IOStorageFamily and xnu across its build/header/lib/static
dependency sets, consistent with that source graph.

## artest diagnostic boundary

The `artest` target links exactly:

- `CoreFoundation.framework`;
- `IOKit.framework`;
- `MediaKit.framework`;
- the project-built `libAppleRAID.a`.

Its source includes `<MediaKit/MKMedia.h>` and
`<MediaKit/MKMediaAccess.h>`. No `MediaKit` project appears in Apple's
10.6.8 OSS release inventory in this repository. MediaKit is therefore
classified as a **closed Snow SDK/runtime framework interface for the diagnostic
tool**, not a missing AppleRAID kernel implementation.

This distinction matters: the AppleRAID KEXT does not link MediaKit and its
runtime provider remains IOStorageFamily/IOMedia.

## Native qualification gate

`tools/native-appleraid-4.0.6-ppc-build.sh` is the next bounded gate. On a
Darwin 10 PowerPC host it builds the aggregate `AppleRAID` target in Deployment
configuration, forcing thin PPC, then verifies:

- `AppleRAID.kext/Contents/MacOS/AppleRAID`;
- `libAppleRAID.a`;
- `artest`.

Building the aggregate target therefore checks the represented kernel/user
interfaces and the installed closed MediaKit SDK link boundary together.

The gate records `file`, `lipo`, and checksum evidence only. It does not
install or load the KEXT, execute `artest`, create/destroy/modify RAID or LVM
sets, open media for destructive access, write metadata, mount storage, or
perform hardware validation.

## Result

The AppleRAID-4.0.6 open-source dependency graph is closed against represented
Snow IOStorageFamily, CF, IOKitUser and xnu source. MediaKit is explicitly
bounded to the diagnostic target as a closed Snow SDK/runtime framework.

No additional AppleRAID implementation mutation is justified by this review.
Native compile/link and all storage/RAID/runtime/hardware behavior remain later
qualification gates.
