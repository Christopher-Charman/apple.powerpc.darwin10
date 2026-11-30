# AppleMediaBay-102.3.1: recover the Leopard PowerPC media-bay donor

## Source identity

- Apple OSS project: `AppleMediaBay`
- tag: `AppleMediaBay-102.3.1`
- upstream commit: `2f18caea5c4999ff19e6ffeabba697673a938823`
- upstream tree: `adc63cb839c28807c76bc06e41515f0f42073d00`
- repository snapshot: `src/releases/10.5.8/AppleMediaBay-102.3.1/`
- tracked blobs: 6

The imported subtree matches the Apple Git tree exactly.

## PowerPC platform/storage role

`AppleMediaBay` is a machine-specific MacIO media-bay controller. Its source matches KeyLargo, Heathrow and OHare media-bay providers, waits for the KeyLargo service when appropriate, maps media-bay configuration registers and participates in platform power management.

The companion `AppleMediaBayATANub` subclasses `AppleMacIODevice`, includes IOATA types, locates ATA nodes underneath the device-tree media-bay and coordinates insertion/removal with the media-bay controller. This ties the donor directly to the already recovered KeyLargo/MacIO and ATA storage layers rather than an optional generic peripheral.

## Scope boundary

This remains an immutable Leopard donor under `src/releases/10.5.8/`. Promotion requires Snow Leopard AppleMacIO/IOATA/platform-function, matching and power-management review before any active working-tree copy is created.

No compilation, media insertion/ejection, ATA activation, register access, KEXT loading or hardware validation is performed on PowerPC-Darwin.org.
