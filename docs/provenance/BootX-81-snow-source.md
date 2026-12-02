# BootX-81: Snow Leopard PowerPC boot working source

## Source identity

The immutable donor remains the official Mac OS X 10.5.8 Apple OSS project
`BootX-81`, upstream commit
`814114e6a6cf10dfa512c520f5a1c1fb9c58a432`, tree
`bbdabe9d297a565705316039581861f438791389`.

The active Snow Leopard PowerPC working source is
`src/powerpc/BootX-81/`, tree
`02d999f120006e11e4174b8d07aa166d5249f95d`.

BootX remains explicitly a Leopard donor adapted for the Snow Leopard
PowerPC reconstruction. It is not relabelled as an Apple 10.6.8 release
member.

## Snow PPC boot-argument handoff

Leopard BootX declared `kBootArgsRevision (1)`. The active Snow PPC XNU
header at `pexpert/pexpert/ppc/boot.h` declares revision 2 and appends:

```c
void *exdata;
unsigned long exdatalen;
```

The working BootX header now matches revision 2 and carries those fields.
`SetUpBootArgs()` explicitly initializes both to zero. Existing boot-args
version 1/version 2 memory-bank handling remains unchanged.

## Snow MKext2 startup cache

Snow Leopard uses format-2 startup mkext archives. Active XNU defines
`MKEXT_VERS_2` and its OSKext implementation reads MKext2 archives,
including compressed plist/executable data.

BootX already verifies and transports the complete mkext archive through a
`DriversPackage-<address>` memory-map entry using the common MKXT/MOSX
header, length and Adler-32 checksum. It does not parse individual archive
entries, so no format-2 body parser is required in BootX.

The working BootX now first looks for the Snow cache path:

`/System/Library/Caches/com.apple.kext.caches/Startup/Extensions.mkext`

on normal boots. If it is absent or rejected, the existing Leopard
`/System/Library/Extensions.mkext` path and then loose
`/System/Library/Extensions` loading remain intact. Safe boot does not take
the new Snow MKext2 fast path.

## Snow boot-cache and blessing closure

The active Snow `kext_tools-180.2.1/bootcaches.plist` now adds:

- `OFBooter = /System/Library/CoreServices/BootX`
- `ppc` to the existing MKext2 architecture list

The existing EFI booter and i386/x86_64 cache entries remain unchanged.

This extends the earlier PPC `kext_tools` restoration rather than replacing
it. The prior active tree was
`a1a85b5819c634628372b847653d71384d573fe5`; after this policy-only delta
the active tree is
`45439a6bc35af1b23f44101b39fd1e21f2008c86`.

Snow `bless-71.3` still defines
`/usr/standalone/ppc/bootx.bootinfo` and documents using it to create/bless
the CoreServices BootX. Snow `IOKitUser-514.16.50` likewise retains
`/System/Library/CoreServices/BootX` for the non-EFI architecture path.
The BootX donor's install rules continue to produce both
`bootx.bootinfo` and `bootx.xcoff` under `/usr/standalone/ppc`.

## Architecture boundary

This promotion is accepted for PPC32/Open Firmware. BootX's build contract is
`INCLUDED_ARCHS=ppc`, and its FAT selector explicitly chooses
`CPU_TYPE_POWERPC`. It does not select `CPU_TYPE_POWERPC64`.

The active `kext_tools` source retains its separately reviewed ppc64
capability, but this BootX promotion makes no PPC64 boot claim.

## Exact deltas

The BootX donor-to-working delta is retained in:

- `patches/BootX-81-snow-ppc-boot.patch`
- `patches/BootX-81-snow-ppc-boot.json`

The new Snow cache-policy delta, layered on the prior active
`kext_tools-180.2.1` tree, is retained in:

- `patches/kext_tools-180.2.1-ppc-ofboot-mkext2.patch`
- `patches/kext_tools-180.2.1-ppc-ofboot-mkext2.json`

## Acceptance boundary

This establishes source-level continuity for the PPC32 Open Firmware booter,
Snow boot-argument layout, Snow MKext2 handoff, boot-cache metadata and bless
path.

It does not validate compilation, linking, image assembly, cache generation,
filesystem blessing, Open Firmware variables, kernel entry, kext execution,
resume/hibernate, or physical PowerPC boot behaviour.

No compilation, image installation, bless mutation, Open Firmware mutation,
boot attempt or hardware validation is performed on PowerPC-Darwin.org.
