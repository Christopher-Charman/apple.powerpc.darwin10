# Built-in PowerPC parallel ATA working sources

## Source identities

Two built-in parallel ATA controller sources are materialized unchanged from
their verified Mac OS X 10.5.8 donors:

| Project | Tag | Upstream commit | Donor/active tree | Blobs |
| --- | --- | --- | --- | ---: |
| AppleKauaiATA | `AppleKauaiATA-121.3.4` | `4e72d7a82339a5f45cf91adf478b98f2721b3ec7` | `77de893402fa465d39036a59b8fc79aaa629fb87` | 9 |
| KeyLargoATA | `KeyLargoATA-111.3.1` | `0a95c1c8ef4fb85ad9223c844520f62024bcf42e` | `0ee9fd8cfc0b3542bdb1cf73f65d410098eebbab` | 6 |

Active paths:

- `src/powerpc/AppleKauaiATA-121.3.4/`;
- `src/powerpc/KeyLargoATA-111.3.1/`.

No source or project metadata is changed during promotion.

## Existing PowerPC build policy

Both KEXT projects already set `VALID_ARCHS = ppc` in the relevant target
metadata. Their current Xcode target configurations remain PPC-valid without an
architecture-widening patch.

## Snow Leopard IOATA compatibility

Both drivers subclass `MacIOATA`, which remains active in
`IOATAFamily-251.0.1`. The Snow source retains the controller methods used by
the drivers, including bus information/configuration, task-file setup, device
interrupts, reset, synchronous I/O, DMA allocation/commands, timing selection
and ATAPI state handling.

`KeyLargoATA` consumes an `AppleMacIODevice` provider. Snow XNU retains
that class and the active AppleKeyLargo/MacIO platform source supplies the
matching platform hierarchy.

`AppleKauaiATA` consumes an `IOPCIDevice`, uses active PPC DBDMA, and
matches `kauai-ata`, `K2-UATA` and `shasta-ata`.

## Kauai polled-I/O path

The Kauai source contains an optional `KauaiPolledAdapter` for sleep/image
I/O. Its `IOPolledInterface` methods—`probe`, `open`, `close`,
`startIO` and `checkForWork`—match Snow Leopard's active
`IOPolledInterface` declarations exactly.

This confirms source/API continuity for that hibernation-facing interface; it
does not validate hibernation operation.

## Acceptance boundary

This promotion establishes editable PowerPC working source and source-level API
continuity. It does not prove KEXT linkage, ATA timing values, DMA descriptor
physical addressing, device detection, cable-mode selection, interrupt
semantics, hibernation/polled I/O or disk correctness.

No compilation, KEXT loading, ATA I/O, DBDMA execution, PCI/MacIO register
access, sleep/hibernate transition or hardware validation is performed on
PowerPC-Darwin.org.
