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

## Snow working-source promotion

The immutable donor remains unchanged at tree `664ce404178bc76400fe72118bc613cddebf6fa7`. A separate PPC32 Snow working source is now materialized at `src/powerpc/AppleSym8xx-122.3.1/`, acceptance tree `8906d50751568ef223da866741dd97c2a3a8e346`, after the obsolete Leopard parallel-SCSI controller/command ABI was ported to Snow `IOSCSIParallelInterfaceController-211`.

See `docs/provenance/AppleSym8xx-122.3.1-snow-source.md` for the exact six-file delta, DMA/script-width constraints, task-management boundary and validation limits.
