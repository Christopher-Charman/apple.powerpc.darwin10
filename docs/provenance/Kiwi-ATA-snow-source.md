# Kiwi ATA PowerPC working sources

## Source identities

The Kiwi root/controller pair is now materialized unchanged from the verified
Mac OS X 10.5.8 donor sources:

| Project | Tag | Upstream commit | Donor/active tree | Blobs |
| --- | --- | --- | --- | ---: |
| AppleKiwiATA | `AppleKiwiATA-102.3.2` | `55c011d577064d14019c493b0571195fe196aa53` | `5c121d7eba9493f155e736d2659240c7e8c05899` | 6 |
| AppleKiwiRoot | `AppleKiwiRoot-105.3.1` | `f7fb7c98552b21abd7bb25ab5fff23d6e823897d` | `6ded1c6d0b6e892973642fed5eface7e8fd20679` | 4 |

Active paths:

- `src/powerpc/AppleKiwiATA-102.3.2/`;
- `src/powerpc/AppleKiwiRoot-105.3.1/`.

No source or project metadata is modified during promotion.

## Root/controller contract

`AppleKiwiRoot` attaches to the Kiwi PCI root, enables PCI bus mastering,
publishes `AppleKiwiDevice` children, provides a local interrupt controller
and coordinates removable-bay state/power events.

`AppleKiwiATA` matches an `AppleKiwiDevice`, subclasses `IOPCIATA`, and
uses its provider's parent `AppleKiwiRoot` only for the shared
`getLock(bool)` serialization path.

The controller source carries an older embedded copy of `AppleKiwiRoot.h`.
The later separately released root header adds only an `IOService *myProvider`
member to the private `AppleKiwiIC` state (plus formatting). The controller
does not instantiate or inspect `AppleKiwiIC`; its only direct
`AppleKiwiRoot` call is `getLock(bool)`, whose declaration is unchanged.
The two public source releases are therefore source-compatible for the
controller/root interface actually consumed here without rewriting either
snapshot.

## Existing PowerPC build contract

Both legacy KEXT targets already set `VALID_ARCHS = ppc`.
`AppleKiwiRoot` additionally retains `OTHER_CFLAGS = "-D_BIG_ENDIAN"`.
No architecture or endian mutation is introduced.

## Snow Leopard API review

The active Snow Leopard IOATA source retains the IOPCIATA/IOATA methods used by
AppleKiwiATA, including bus information/configuration, command execution,
interrupt/timeout handling, DMA start, register access, I/O timing and task-file
mapping.

The active IOPCIFamily retains the PCI bus-master and register-memory mapping
interfaces used by AppleKiwiRoot. Snow's PPC32
`IOInterruptVectorNumber` remains `long`, matching the root's simplified
interrupt-controller overrides.

Snow IOService retains both `callPlatformFunction(const OSSymbol *, ...)` and
`callPlatformFunction(const char *, ...)`, which cover the removable-bay
callbacks used by `AppleKiwiDevice`.

The actual platform-do-function properties and device-tree handlers for tray
presence, bay switch events, LEDs and bay power are machine/runtime data.
Their existence and semantics are not inferred from source compatibility and
remain a hardware/device-tree validation boundary.

## Acceptance boundary

This promotion establishes editable PowerPC working source and source-level
API compatibility. It does not prove KEXT linkage, PDC/Kiwi PCI register
semantics, interrupt routing, DMA/address behavior, removable-bay event
handlers, LED/power platform functions, sleep/wake sequencing or disk I/O.

No compilation, KEXT loading, PCI/ATA access, DMA execution, bay power/event
action or hardware validation is performed on PowerPC-Darwin.org.
