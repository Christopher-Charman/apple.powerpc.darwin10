# Leopard PCCard ATA donor layer

This layer recovers three exact Mac OS X 10.5.8 PC Card / ATA source trees as immutable donors:

| Project | Apple tag | Commit | Exact tree | Blobs |
| --- | --- | --- | --- | ---: |
| IOPCCardFamily | `IOPCCardFamily-48` | `f7a51f4313db952d2551bf391dfd7aeeb772d061` | `01c7f3bab1a4e9e34c44b4cfcbd645c8857e6c0e` | 82 |
| ApplePCCardATA | `ApplePCCardATA-103.3.2` | `ef7b52cae356942e676d8992802fa178e4e96911` | `4295d2b9b086ee979a29cbb0a87322ec18f390c8` | 4 |
| ApplePCCard16ATA | `ApplePCCard16ATA-113` | `d8d6fc57aa1c3516643e75128eaf0e4c934a4dc4` | `25becbed83abf4a70c1e9fe734610e8ef755a6a2` | 3 |

All three repository subtrees match the listed Apple Git trees exactly, including historical project artifacts preserved through raw Git blobs.

## Source-backed dependency chain

`IOPCCardFamily` supplies both CardBus and 16-bit PC Card nubs. Its public `IOPCCard16Device` is an `IOService` created and published when a 16-bit card is discovered, and its I/O helpers explicitly encapsulate architecture differences including the PowerPC `eieio` ordering instruction. `IOPCCard16Enabler` configures resources and windows for those nubs.

`ApplePCCard16ATA` is the bridge from that family into ATA. Its source states that it translates between the ATA compatibility nub and the `IOPCCard16Device` published when an ATA PC Card is inserted. It subclasses `IOPCCard16Enabler`, consumes `IOPCCard16Device`, publishes the `pccard-ata` compatibility value and declares `com.apple.iokit.IOPCCardFamily`.

`ApplePCCardATA` then consumes the compatible provider and subclasses `IOATAController`. Its project matches `ApplePCCard16ATA` and declares `com.apple.iokit.IOATAFamily`.

Together these sources form a bounded PC Card storage path rather than three unrelated historical projects.

## Scope boundary

These are immutable Leopard donors under `src/releases/10.5.8/`. Promotion into `src/powerpc/` requires explicit Snow Leopard IOPCCardFamily/IOATA/IOPCI KPI, matching, power-management and CardBus/16-bit resource-allocation review.

No compilation, card insertion/ejection, ATA I/O, CardBus configuration, KEXT loading or hardware validation is performed on PowerPC-Darwin.org.

## Promoted PowerPC working source

The immutable donor snapshots remain unchanged. Reviewed active copies are now
materialized at `src/powerpc/IOPCCardFamily-48/`,
`src/powerpc/ApplePCCard16ATA-113/` and
`src/powerpc/ApplePCCardATA-103.3.2/`.

Implementation blobs remain donor-identical. Project metadata constrains the
accepted core family KEXT and ATA targets to PPC. The separate
`ApplePMUPCCardEject` target is now also source/API/build-policy accepted for
PPC32 because the later ApplePMU client ABI it consumes is reconstructed and
regression locked; the target remains optional and its ApplePMU attachment,
interrupt delivery and physical ejection remain runtime/native boundaries.
Historical ApplePMU implementation and OpenPMU interface-reconstruction evidence
remain pinned separately; neither by itself
accepts this target.

See `docs/provenance/PCCard-ATA-snow-source.md`.
