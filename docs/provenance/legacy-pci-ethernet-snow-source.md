# Legacy PCI Ethernet: Snow Leopard PowerPC32 working sources

## Source identities

The immutable Leopard 10.5.8 donors remain unchanged. `Apple3Com3C90x-10` is pinned to upstream commit `f3ef70f352afc4e3a8efd01eec888efe8e5166b2` and donor tree `23c37c8869b191fee82ddef3c55bbc66493464d6`; its active PPC32 tree is `2b64a3b29f098cff42025ebf08ea5cb93993fd7c`. `AppleIntel8255x-19` is pinned to commit `ec82c86b01ce7fb5a0f6f023575c955cb0587901` and donor tree `3a9df3846d0a85a01f94c8998e78278f0c8c5135`; its active PPC32 tree is `65d79e5aa063e8489d33a2046a421c5f6dca7317`.

All C/C++ and header blobs in the active copies are byte-identical to their donors. Only project build metadata changes.

## Snow networking, PCI and power compatibility

Both drivers remain `IOEthernetController` subclasses consuming `IOPCIDevice`. Active `IONetworkingFamily-65.2.1` retains their Ethernet/controller methods and `IOMbufLittleMemoryCursor::withSpecification`. Active `IOPCIFamily-144` retains PCI configuration, mapping, memory-enable and bus-master interfaces. Snow XNU retains the IOService power-management contracts used by both drivers.

## PPC32 and endian boundary

These drivers are admitted only for `ppc`, not `ppc64`. Their descriptor/ring paths contain 32-bit physical-address fields. Snow XNU defines `IOPhysicalAddress` as 32-bit outside the LP64 kernel path and 64-bit in the LP64 path, so PPC64 remains outside acceptance pending a separate DMA-layout adaptation.

Both implementations explicitly use little-endian PCI/device helpers (`OSReadLittle*`, `OSWriteLittle*`, and host/little-endian swaps), preserving the big-endian PowerPC host/device conversion at source level.

## Build-policy corrections

`Apple3Com3C90x` gains one target-level `VALID_ARCHS = ppc`.

`AppleIntel8255x` gains `VALID_ARCHS = ppc` in its normal Development and Deployment target configurations. Its separate `Deployment-Embedded` configuration deliberately remains `VALID_ARCHS = i386` and is not accepted for PowerPC.

Exact deltas are retained in `patches/Apple3Com3C90x-10-ppc32-arch.patch` and `patches/AppleIntel8255x-19-ppc32-arch.patch`.

## Acceptance boundary

This establishes editable, source-reconciled PPC32 working trees. It does not validate descriptor coherency, interrupt ordering, PCI BAR behaviour, EEPROM/PHY programming, power-state transitions, packet traffic or hardware support. No compilation, linking, KEXT loading, PCI access, DMA execution, network activation or hardware validation is performed on PowerPC-Darwin.org.
