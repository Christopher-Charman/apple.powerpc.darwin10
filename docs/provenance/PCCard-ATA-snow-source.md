# PC Card ATA: Snow Leopard PowerPC working sources

## Source identities

Three exact Leopard 10.5.8 donors are materialized into the active PowerPC working tree:

| Project | Upstream commit | Donor tree | Active tree |
| --- | --- | --- | --- |
| `IOPCCardFamily-48` | `f7a51f4313db952d2551bf391dfd7aeeb772d061` | `01c7f3bab1a4e9e34c44b4cfcbd645c8857e6c0e` | `9c7ac5d4e1e7df1df2bdbd7c3359712d3b967f28` |
| `ApplePCCard16ATA-113` | `d8d6fc57aa1c3516643e75128eaf0e4c934a4dc4` | `25becbed83abf4a70c1e9fe734610e8ef755a6a2` | `9973e3d79e05eb688f819a628c73fd7ec1e18429` |
| `ApplePCCardATA-103.3.2` | `ef7b52cae356942e676d8992802fa178e4e96911` | `4295d2b9b086ee979a29cbb0a87322ec18f390c8` | `e8c54d181d427f3a2351fcdaba66d8d871507d37` |

All C/C++ and header blobs remain byte-identical to the immutable donors. Only project build metadata changes.

## Accepted dependency chain

The accepted path is:

`IOPCCardFamilyKext`
→ `IOPCCard16Device` / `IOPCCard16Enabler`
→ `ApplePCCard16ATA`
→ `ApplePCCardATA`
→ Snow `IOATAFamily-251.0.1`.

The family’s aggregate `IOPCCardFamily` target depends only on `IOPCCardFamilyKext`; it does not require the separate `ApplePMUPCCardEject` target.

Snow `IOPCIFamily-144` retains the `IOPCI2PCIBridge` and `IOPCIDevice` interfaces used by the family, including bus probing/resource publication, configuration-space access, device-memory mapping, memory-enable and bus-master controls. Snow XNU retains the IOService matching, termination, publication and power-management methods used by the family.

Snow `IOATAFamily-251.0.1` retains the `IOATAController` contracts consumed by `ApplePCCardATA`, including `provideBusInfo`, `selectConfig`, `getConfig`, `configureTFPointers`, `handleDeviceInterrupt` and `synchronousIO`.

The family’s PowerPC I/O accessors explicitly execute `eieio` after I/O-space operations, preserving the architecture-specific ordering path already present in the Leopard source.

## Build-policy corrections

The active working tree makes only these build-policy changes:

- `IOPCCardFamilyKext`: Development, Deployment and Default each gain `VALID_ARCHS = ppc`.
- `ApplePCCard16ATA`: its single legacy KEXT target gains `VALID_ARCHS = ppc`.
- `ApplePCCardATA`: its donor `VALID_ARCHS = "ppc i386"` is narrowed to `VALID_ARCHS = ppc`.

The exact deltas are retained under `patches/*PCCard*-ppc-arch.patch`.

## ApplePMU boundary

`ApplePMUPCCardEject` is deliberately not accepted by this promotion. Its source waits for an `ApplePMU` service and calls the platform functions `registerForPMUInterrupts`, `deRegisterClient` and `sendMiscCommand`. The required ApplePMU provider source is not represented in the active working tree.

The PMU eject target is therefore left unchanged and unconstrained. Core PC Card/CardBus discovery and the ATA storage chain remain independently reviewable because the aggregate family target does not depend on it.

## Acceptance boundary

This establishes editable, source-reconciled PowerPC working source for the core PC Card family and ATA chain. It does not validate CardBus bridge programming, resource-window allocation, hot insertion/ejection, PMU-controlled physical ejection, interrupt delivery, ATA timing, disk I/O, sleep/wake behaviour or hardware compatibility.

No compilation, linking, KEXT loading, card insertion/ejection, CardBus configuration, ATA I/O or hardware validation is performed on PowerPC-Darwin.org.


## Follow-on ApplePMUPCCardEject acceptance — 18 December 2026

The ApplePMU boundary above is retained as the original core/ATA acceptance
point. The later ApplePMU client ABI is now source-complete and regression
locked, so the optional `ApplePMUPCCardEject` target is accepted separately
at source/API/build-policy level.

Its implementation, plist and headers remain donor-identical. Development,
Deployment and Default now explicitly set `ARCHS = ppc` and
`VALID_ARCHS = ppc`. The current cumulative IOPCCardFamily working tree is
`75915bc4513fc6421a97c4d4f6c0601af403e807`, still differing from the exact
donor only in the Xcode project.

The target remains optional: the `IOPCCardFamily` aggregate does not depend on
it. ApplePMU provider attachment, PMU interrupt delivery and physical card
ejection remain runtime/native validation boundaries. See
`docs/provenance/IOPCCardFamily-48-pmu-eject-snow-source.md`.
