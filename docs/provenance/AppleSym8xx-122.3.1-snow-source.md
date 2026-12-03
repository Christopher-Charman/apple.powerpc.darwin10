# AppleSym8xx-122.3.1: Snow Leopard PowerPC32 SCSI source port

## Source identity

The immutable Leopard donor remains `src/releases/10.5.8/AppleSym8xx-122.3.1/`, Apple tag `AppleSym8xx-122.3.1`, upstream commit `2e29aa98b78ca1972de2a186d3dd096a6aa87d6d`, exact donor tree `664ce404178bc76400fe72118bc613cddebf6fa7`.

The Snow Leopard PowerPC working source is materialized at `src/powerpc/AppleSym8xx-122.3.1/`, acceptance tree `8906d50751568ef223da866741dd97c2a3a8e346`.

Only six blobs differ from the donor:

- `AppleSym8xx.xcodeproj/project.pbxproj`;
- `Sym8xxClient.cpp`;
- `Sym8xxController.h`;
- `Sym8xxExecute.cpp`;
- `Sym8xxInit.cpp`;
- `Sym8xxSRB.h`.

The original Symbios register definitions, script source/listing/image, `Sym8xxInterface.h`, `Sym8xxMisc.cpp`, legacy PBX project and `nasmpb` artifact remain byte/mode-identical to the donor.

## Why a direct SCSI-family port is required

The Leopard driver subclasses `IOSCSIParallelController` and consumes `IOSCSIParallelCommand` through the removed `IOSCSIParallelInterface.h` compatibility API. Snow `IOSCSIParallelFamily-211.0.0` no longer contains that controller/header/command ABI; its HBA interface is `IOSCSIParallelInterfaceController` with `SCSIParallelTaskIdentifier` tasks.

Apple's public IOSCSIParallelFamily history retains the old compatibility controller through `IOSCSIParallelFamily-152.1.1`, but that is a complete obsolete command/device framework rather than a header shim. Importing it into Snow would duplicate the SCSI stack. Apple published no later AppleSym8xx source that performs the migration, and indexed public source search found no existing `IOSCSIParallelInterfaceController` port.

The working source therefore adapts the AppleSym8xx family boundary directly to Snow 211 while preserving the donor PCI/register/script engine.

## Snow task and completion model

`Sym8xxSCSIController` now subclasses `IOSCSIParallelInterfaceController` and implements Snow's controller lifecycle, HBA report, feature, interrupt and `ProcessParallelTask` entry points.

Each Snow `SCSIParallelTask` supplies physically contiguous HBA-private storage. AppleSym8xx uses that storage directly as its `SRB`, obtains its physical descriptor with `GetHBADataDescriptor()`, and rejects any HBA task address above 32 bits before encoding an SRB/Nexus pointer into the Symbios script.

Target, LUN, CDB, transfer direction/count, tag attributes and feature-negotiation requests are read through Snow's protected controller accessors. Completion reports:

- realized byte count through `SetRealizedDataTransferCount()`;
- parallel feature results through `SetSCSIParallelFeatureNegotiationResult()`;
- final service/task status through `CompleteParallelTask()`.

The donor's synthetic REQUEST SENSE path is removed. `IOSCSIParallelInterfaceController-211` reports `DoesHBAPerformAutoSense() == false`, leaving CHECK CONDITION autosense to the Snow parallel-family/device layer.

## DMA and script-width constraints

The Symbios script engine stores addresses in little-endian 32-bit fields. The port therefore uses each task's Snow `IODMACommand` with:

- 32 address bits;
- mapped DMA;
- 4-byte alignment;
- at most 64 data segments;
- maximum segment size `0x00ffffff` bytes.

The donor historically allowed `0x01000000` as a cursor segment size. The script format stores the byte count in the low 24 bits, so an exact 16 MiB segment would encode a zero length. The Snow port caps a segment at 16 MiB minus one byte instead.

`gen32IOVMSegments()` supplies mapped 32-bit I/O virtual segments. The port pairs task-range `prepare()`/`complete()` calls so Snow's mapping/bounce rules are honored. The old `IOBigMemoryCursor` path is removed.

PCI register/RAM mappings, the contiguous adapter page and HBA task-data physical addresses are all rejected if they exceed `0xffffffff` before they are narrowed into script-visible addresses.

## Tagged nexus mapping

The donor script format uses one-byte nexus tags. Untagged tasks retain the donor's `target * 8 + lun` IDs in the 0-127 range. Tagged Snow tasks are assigned an internal free Symbios script tag from 128-255 rather than truncating Snow's 64-bit `SCSITaggedTaskIdentifier`.

## Interrupt, reset and lifecycle ownership

Snow `IOSCSIParallelInterfaceController` creates and owns the interrupt event source. AppleSym8xx now implements `HandleInterruptRequest()` instead of registering a second PCI interrupt source.

The donor's internal script abort-current and bus-reset recovery remain. After a detected bus reset the active nexus table is cleared, outstanding Snow tasks are completed as delivery failures, target negotiation clocks are reset, the script engine is restarted, and `NotifyClientsOfBusReset()` informs the family. The initial controller reset is suppressed from client notification.

Initialization now clears all owned resource pointers before use and calls `TerminateController()` on partial failure. Termination releases both PCI mappings and the contiguous adapter page.

## Public task-management boundary

The donor's old external abort/reset operations depended on synthetic `IOSCSIParallelCommand` objects. Snow 211 exposes Abort/Clear/Reset request methods, but its corresponding six `Complete*` callbacks are empty stubs. Preserving the old asynchronous command-object implementation would therefore create completion semantics the Snow family cannot consume.

The port explicitly returns `kSCSIServiceResponse_FUNCTION_REJECTED` for the six public task-management requests while retaining internal script/bus-reset error recovery. This boundary is source-verifiable and avoids claiming unsupported task-management behavior.

## Build policy and dependencies

The Development, Deployment and Default AppleSym8xx KEXT configurations explicitly set `VALID_ARCHS = ppc`.

The embedded KEXT metadata retains `IOPCIFamily`, `IOSCSIFamily` and kernel dependencies and adds the direct Snow `com.apple.iokit.IOSCSIParallelFamily` dependency at version `2.1.1`.

## Acceptance boundary

This is source/API/build-policy acceptance for a PPC32 Snow controller port. It establishes an editable Snow-family implementation and guards the exact donor delta. It does not establish successful compilation or linkage, PCI attachment, MMIO safety, interrupt delivery, SCSI command execution, DMA behavior, negotiation timing, bus reset behavior, disk I/O, bootability or hardware compatibility.

No compilation, linking, KEXT loading, PCI MMIO, interrupt delivery, SCSI I/O, DMA execution, bus reset, transfer negotiation or hardware validation is performed on PowerPC-Darwin.org.

Exact delta: `patches/AppleSym8xx-122.3.1-snow-scsi-port.patch`.
Manifest: `patches/AppleSym8xx-122.3.1-snow-scsi-port.json`.
Regression: `tests/test_apple_sym8xx_snow_source.py`.
