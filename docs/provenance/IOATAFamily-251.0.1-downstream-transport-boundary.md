# IOATAFamily-251.0.1 downstream transport boundary

## Objective

Close the source-facing producer/consumer boundary from accepted Snow Leopard PowerPC `IOATAFamily-251.0.1` into the already-accepted `IOATAPIProtocolTransport-251.0.1`, without changing either implementation source or fabricating a replacement transport/provider.

## IOATAFamily producer contract

`IOATAFamily.kext` is version `2.5.1`. Its own bundle declares only Darwin KPI dependencies (`bsd`, `iokit`, `libkern`, and `mach` >= 8.0.0), represented by canonical `xnu-1504.15.3`.

The family exports the ATA client surface, including `IOATADevice.h`, `IOATAController.h`, `IOATACommand.h`, and related public headers into the Kernel.framework ATA header path. `IOATADevice` is therefore a concrete source-owned provider class, not an inferred runtime-only symbol.

## Downstream transport contract

The accepted `IOATAPIProtocolTransport-251.0.1` personality matches:

- `IOProviderClass = IOATADevice`;
- `com.apple.iokit.IOATAFamily >= 1.4.8f1`.

The canonical producer is `IOATAFamily-251.0.1` at bundle version `2.5.1`, satisfying that declared floor. The transport's separate IOSCSI architecture-model dependency remains the already-classified closed Snow SDK/runtime provider boundary from PR #491; this review does not widen or reinterpret it.

This establishes the source-facing chain:

`ATA controller subclass -> IOATAFamily / IOATADevice -> IOATAPIProtocolTransport -> IOSCSI architecture-model interface`.

The first two segments are represented by accepted source in this repository. The final IOSCSI provider remains explicitly closed as previously recorded.

## Native qualification gate

`tools/native-ioatafamily-251.0.1-downstream-ppc-build.sh` is a bounded Darwin 10 PowerPC build-only gate. It:

1. builds `IOATAFamily` as thin PPC;
2. inspects the produced `IOATAFamily.kext`;
3. invokes the existing `native-ioatapi-251.0.1-ppc-build.sh` gate to build and inspect the downstream transport/logger path on the same source revision.

It does not install or load either KEXT, execute the logger, issue ATA/ATAPI/SCSI commands, perform storage I/O, mount media, or claim hardware behavior.

## Result

The previously open IOATAFamily downstream transport dependency boundary is source-closed against the accepted `IOATAPIProtocolTransport-251.0.1` consumer and canonical Darwin 10 KPI source. No IOATAFamily or IOATAPI implementation mutation is justified by this review.

Native compile/link remains a separate qualification result until the gate is executed on an admitted Darwin 10 PowerPC host.
