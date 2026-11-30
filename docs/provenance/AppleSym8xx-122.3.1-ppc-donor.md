# AppleSym8xx-122.3.1: recover the Leopard PowerPC SCSI donor

## Source identity

- Apple OSS project: `AppleSym8xx`
- tag: `AppleSym8xx-122.3.1`
- upstream commit: `2e29aa98b78ca1972de2a186d3dd096a6aa87d6d`
- upstream tree: `664ce404178bc76400fe72118bc613cddebf6fa7`
- repository snapshot: `src/releases/10.5.8/AppleSym8xx-122.3.1/`
- tracked blobs: 14

The imported repository subtree matches the upstream Apple Git tree exactly, including the historical binary/project artifact preserved through a raw Git blob.

## SCSI/PCI role

The KEXT matches `apple53C8xx` and `Apple53C875Card` devices with an `IOPCIDevice` provider and declares both `com.apple.iokit.IOPCIFamily` and `com.apple.iokit.IOSCSIFamily`.

`Sym8xxSCSIController` subclasses `IOSCSIParallelController`, stores an `IOPCIDevice` provider, initializes the Symbios 875/895/896 PCI controller, loads its script engine, manages tagged SCSI request blocks and handles SCSI bus reset/interrupt/completion paths.

This is therefore a discrete PCI SCSI storage donor, separate from the recovered ATA/SATA and PCCard ATA layers.

## Scope boundary

This remains an immutable Leopard donor under `src/releases/10.5.8/`. Promotion requires Snow Leopard IOPCIFamily/IOSCSIFamily KPI, DMA/script-address-width, endian, matching and interrupt-path review before any active working-tree copy is created.

No compilation, PCI register access, SCSI bus reset, disk I/O, KEXT loading or hardware validation is performed on PowerPC-Darwin.org.
