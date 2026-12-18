# IOPCCardFamily-48: ApplePMUPCCardEject Snow PPC32 closure

## Acceptance context

The core `IOPCCardFamily-48` and ATA chain were already accepted as PPC32 working source while the separate `ApplePMUPCCardEject` target remained intentionally unconstrained. That earlier decision was correct at its acceptance point: the later ApplePMU client ABI had not yet been reconstructed.

The ApplePMU client contract is now source-complete and regression-locked. This follow-on accepts the optional PMU-controlled eject target at **source/API/build-policy** level while keeping ApplePMU provider attachment and physical ejection as runtime gates.

## Source identity

The immutable Leopard donor remains tree `01c7f3bab1a4e9e34c44b4cfcbd645c8857e6c0e`. The prior core-family acceptance point remains tree `9c7ac5d4e1e7df1df2bdbd7c3359712d3b967f28`.

The cumulative current working tree is `75915bc4513fc6421a97c4d4f6c0601af403e807`. Every C/C++/header/plist implementation artifact remains donor-identical. The only active delta remains `IOPCCardFamily.xcodeproj/project.pbxproj`.

## Snow class and provider compatibility

`ApplePMUPCCardEject` subclasses the already-active `IOPCCardEjectController`. The superclass retains both operations the target uses:

- `requestCardEjection()`, which routes an eject request through `IOPCCardBridge`;
- `ejectCard()`, overridden by the PMU subclass after the physical eject command.

The target's provider is `IOPCIDevice`; Snow `IOPCIFamily-144` retains that IOService class. Snow XNU retains `serviceMatching`, `waitForService` and both string/symbol `callPlatformFunction` entry points used to locate and call `ApplePMU`.

Its personalities remain provider-neutral at the PCI layer: two socket personalities match `IOPCIDevice`, category `IOPCCardEjectController`, and `AAPL,pmu-socket-number`.

## ApplePMU contract closure

The source consumes exactly the ABI already recorded in `docs/provenance/ApplePMU-snow-client-contract.md`:

- `registerForPMUInterrupts(mask, callback, caller)` with mask `0x04`;
- `deRegisterClient(caller, mask)`;
- `sendMiscCommand` using the shared parameter block containing command, send length/buffer and reply length/buffer.

The physical eject request is Apple PMU command `0x4C` with one socket byte. The callback shape is the accepted `IOService *client, UInt8 matchingMask, UInt32 length, UInt8 *buffer`; this target interprets `buffer[0]` as the eject operation and `buffer[1]` as the socket.

This closes the consumer ABI. It does **not** make the reconstructed ApplePMU provider active or claim PMU interrupt/eject behavior.

## Build-policy correction

The target's Development, Deployment and Default configurations were previously unconstrained. The active project now adds both:

- `ARCHS = ppc`;
- `VALID_ARCHS = ppc`.

The core PC Card aggregate still does not depend on `ApplePMUPCCardEject`; the target remains optional and separately loadable.

## Reproducibility and native gate

`patches/IOPCCardFamily-48-pmu-eject-ppc.patch` is the cumulative exact-donor → current project patch, retaining the earlier core-family architecture corrections and adding this target.

`tools/native-iopccardfamily-48-pmu-eject-ppc-build.sh` builds only `ApplePMUPCCardEject` on Darwin 10 PowerPC, verifies its executable as thin PPC and records Mach-O/symbol evidence. It does not load the KEXT or require a live ApplePMU service.

No native compile/link, KEXT-load, PMU attachment, interrupt delivery, card insertion/ejection or hardware result is claimed.
