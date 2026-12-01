# K2 SATA PowerPC working sources

## Source identities

The K2 SATA root/controller pair is materialized unchanged from the verified
10.5.8 donor source:

| Project | Tag | Upstream commit | Donor/active tree | Blobs |
| --- | --- | --- | --- | ---: |
| AppleK2SATA | `AppleK2SATA-104.3.2` | `bc2cc26b253a632989d39bd11f7aad08c1395cae` | `4e26e27091a0ebc97ec754a5215bb4a59014b290` | 5 |
| AppleK2SATARoot | `AppleK2SATARoot-105.2.2` | `de21aee7b3ae37e2d9c86ff4c2fcbd53496f682d` | `bd6f18082295edfd7ce13ece9a6c4af9c01409e8` | 4 |

Active paths:

- `src/powerpc/AppleK2SATA-104.3.2/`;
- `src/powerpc/AppleK2SATARoot-105.2.2/`.

No donor file is modified during promotion.

## Root/controller chain

`AppleK2SATARoot` attaches to the K2 SATA PCI device, enables PCI bus
mastering, maps the SATA register window, creates an `AppleK2SATAIC`
interrupt controller and publishes `AppleK2SATADevice` nubs for the SATA
ports.

`AppleK2SATA` matches those `AppleK2SATADevice` providers and subclasses
Snow Leopard's `IOPCIATA`. Its source provides the controller-specific
task-file mapping, SATA status/error/control access, interrupt filtering,
hot-swap handling, IOATA configuration and PCI bus-master DMA path.

## Existing PowerPC build contract

Both projects are legacy Project Builder projects whose KEXT target directly
sets `VALID_ARCHS = ppc`.

The controller retains `OTHER_CFLAGS = "-mno-string"`. The root retains
`OTHER_CFLAGS = "-D_BIG_ENDIAN"`. No architecture or endian mutation is
needed.

## Snow Leopard API review

The active Snow `IOATAFamily-251.0.1` retains the reviewed controller methods
with compatible signatures, including `provideBusInfo`, `selectConfig`,
`getConfig`, `executeCommand`, `handleDeviceInterrupt`,
`handleTimeout`, `checkTimeout`, `synchronousIO`, `selectDevice`,
`issueCommand`, `softResetBus`, `startDMA`, `registerAccess`,
`selectIOTiming` and `configureTFPointers`.

Snow `IOPCIATA` retains the DMA allocation/descriptor/channel methods used by
the controller.

The root's simplified interrupt-controller overrides remain compatible with
Snow `IOInterruptController`; in PPC32 builds
`IOInterruptVectorNumber` remains typedef'd as `long`, matching the donor
signatures.

Snow IOPCIFamily retains PCI configuration, bus-master and device-memory
mapping APIs used by the root/controller.

## Acceptance boundary

This promotion establishes source/API compatibility and editable working source.
It does not prove KEXT linkage, SATA register semantics on every K2 revision,
DMA descriptor physical-address behavior, hot-swap sequencing, sleep/wake
restore, interrupt routing or disk I/O.

No compilation, KEXT loading, PCI/SATA register access, DMA programming,
hot-swap action or hardware validation is performed on PowerPC-Darwin.org.
