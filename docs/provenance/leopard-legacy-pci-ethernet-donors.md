# Leopard legacy PCI Ethernet donor layer

This layer recovers two exact Mac OS X 10.5.8 PCI Ethernet driver sources as immutable donors:

| Project | Apple tag | Commit | Exact tree | Blobs |
| --- | --- | --- | --- | ---: |
| Apple3Com3C90x | `Apple3Com3C90x-10` | `f3ef70f352afc4e3a8efd01eec888efe8e5166b2` | `23c37c8869b191fee82ddef3c55bbc66493464d6` | 11 |
| AppleIntel8255x | `AppleIntel8255x-19` | `ec82c86b01ce7fb5a0f6f023575c955cb0587901` | `3a9df3846d0a85a01f94c8998e78278f0c8c5135` | 12 |

Both repository subtrees match the listed Apple Git trees exactly.

## Legacy PCI networking role

These drivers share the same bounded system role rather than the machine-specific KeyLargo path used by the recovered GMAC donor.

`Apple3Com3C90x` subclasses `IOEthernetController`, consumes an `IOPCIDevice`, installs as an `IONetworkingFamily.kext` plug-in and declares IONetworkingFamily/IOPCIFamily. Its source contains PCI configuration, descriptor-ring DMA, EEPROM, MII/PHY and 3C900/3C905 family media support.

`AppleIntel8255x` likewise subclasses `IOEthernetController`, consumes `IOPCIDevice`, matches the Intel 8255x family, and declares IONetworkingFamily/IOPCIFamily. Its source contains PCI configuration/power management, EEPROM, PHY, interrupt and Ethernet-ring paths.

Together they form the legacy PCI Ethernet donor layer for systems/adapters not served by built-in GMAC.

## Scope boundary

These remain immutable Leopard donors under `src/releases/10.5.8/`. Promotion requires explicit Snow Leopard IONetworkingFamily/IOPCIFamily KPI, DMA/address-width, power-management, matching and endian review.

No compilation, PCI register access, network activation, DMA, PHY programming, KEXT loading or hardware validation is performed on PowerPC-Darwin.org.
