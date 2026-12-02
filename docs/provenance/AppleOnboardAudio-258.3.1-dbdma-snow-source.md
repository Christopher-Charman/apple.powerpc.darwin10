# AppleOnboardAudio-258.3.1: PowerPC DBDMA engine working source

## Source identity

The exact Leopard `AppleOnboardAudio-258.3.1` donor remains immutable at upstream commit `46f2f8a643cc36e1332feece6e39dd42a37302ab`, donor tree `88fd23eb2748bfbdd0899d62fc01358f627c56a7`.

The active working tree is `src/powerpc/AppleOnboardAudio-258.3.1/`, tree `227dafa86672fd60bc026047b4dadc4689e791c4`.

All implementation C/C++/assembly/header blobs remain byte-identical to the donor. The only changed blob is `AppleOnboardAudio.xcodeproj/project.pbxproj`.

## Accepted target boundary

This promotion accepts only the PowerPC DBDMA audio-engine layer:

- `AppleDBDMAAudio` KEXT: Debug, Debug_KPrintf, Release and Default now explicitly set `VALID_ARCHS = ppc`.
- `AppleDBDMAAudioLib`: all four configurations already set `VALID_ARCHS = ppc` in the donor and are unchanged.

The `AppleDBDMAAudio` project target has exactly one target dependency: `AppleDBDMAAudioLib`. Its sources are `AppleDBDMAAudio.cpp` plus the in-tree DSP processing sources; its static library supplies the DBDMA clipping/floating-point support.

## Snow IOAudioFamily continuity

The donor `AppleDBDMAAudio` class subclasses `IOAudioEngine`. Active Snow `IOAudioFamily-183.4.2` retains the donor override contracts used by this target, including:

- `initHardware(IOService *)`;
- `performAudioEngineStart()` and `performAudioEngineStop()`;
- `getCurrentSampleFrame()`;
- `clipOutputSamples(...)` and `convertInputSamples(...)`;
- `resetClipPosition(...)`;
- `performFormatChange(IOAudioStream *, const IOAudioStreamFormat *, const IOAudioSampleRate *)`;
- `stop(IOService *)`.

The target therefore has a represented source-level IOAudio superclass contract without reverting IOAudioFamily.

## Snow DBDMA continuity

The donor uses PowerPC `IODBDMAChannelRegisters`, `IODBDMADescriptor`, `IODBDMAStart`, `IODBDMAStop`, `IODBDMAReset`, `IOGetDBDMAChannelStatus`, `IOSetDBDMAChannelControl` and `IOSetDBDMABranchSelect`. These interfaces remain present in Snow XNU `IOKit/ppc/IODBDMA.h`.

The DBDMA register/descriptor helpers in that header retain swapped 32-bit accessors, preserving the controller's PowerPC DBDMA representation at source level.

## Provider and codec boundary

`AppleDBDMAAudio.cpp` includes the main `AppleOnboardAudio` provider interface and calls provider methods for power state, format changes and platform-interface setup. That provider target is not accepted by this increment.

The main `AppleOnboardAudio` KEXT configurations remain unconstrained, and the codec/transport targets—including AppleOnyxAudio, AppleTopazAudio, AppleTAS3004Audio, AppleToonieAudio and AppleIOI2CAudioCodec—remain outside this acceptance pending their own IOAudio/I2C/GPIO/I2S/platform reconciliation.

This target-specific promotion therefore establishes an editable and source-compatible DBDMA engine layer without claiming a complete onboard-audio stack.

## Acceptance boundary

No compilation, linking, KEXT loading, provider attachment, DMA activation, audio I/O, codec I2C transaction, GPIO access, sleep/wake exercise or hardware validation is performed on PowerPC-Darwin.org.

Exact project delta: `patches/AppleOnboardAudio-258.3.1-dbdma-ppc.patch`.
Manifest: `patches/AppleOnboardAudio-258.3.1-dbdma-ppc.json`.

## Subsequent target-level project updates

The active AppleOnboardAudio tree may advance beyond the DBDMA acceptance tree `227dafa86672fd60bc026047b4dadc4689e791c4` as additional targets in the same Xcode project are reconciled. The DBDMA guard therefore pins that historical acceptance hash in its manifest while continuing to require donor-identical implementation blobs and the accepted DBDMA KEXT/library build settings in the current active tree.

## Provider boundary superseded by separate review

The DBDMA acceptance intentionally left the modern `AppleOnboardAudio` runtime provider unaccepted at that time. A later independent provider review now accepts the provider implementation and PPC32 build policy while preserving unresolved Onyx/Toonie package/runtime coverage. The DBDMA manifest keeps its original boundary as historical evidence; current acceptance is recorded separately in `docs/provenance/AppleOnboardAudio-258.3.1-modern-provider-snow-source.md`.
