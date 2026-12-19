# IOADBFamily-6: restore the PMU-backed ADB controller as PPC32 working source

## Source identity

The immutable Apple 10.5.8 donor remains:

- tag: `IOADBFamily-6`;
- upstream commit: `228caa6338975842d71d2bb671c967214c02d83b`;
- donor tree: `2a1a5e26636168143bdff3a3def412f004ffea1c`;
- tracked entries: 15.

The current active tree is
`894750c7a79597a68534e56a230e12b2e96a9443`. Every C/C++/header blob is
byte-identical to the Apple donor. The only donor-to-working-tree difference is
`IOADBFamily.pbproj/project.pbxproj`, where the IOADBFamily KEXT target retains
the already accepted `VALID_ARCHS = ppc` build-policy constraint.

This supersedes the earlier provider-neutral core-only active state at
`42f6b32802beffb62eed375cf25eb519415df19a`; that earlier acceptance remains
recorded by `IOADBFamily-6-core-snow-source.md`, its manifest, patch and
regression.

## Restored Apple target surface

Apple's original IOADBFamily project now again:

- compiles `platform/drvApplePMU/IOPMUADBController.cpp` alongside the four
  provider-neutral IOADB sources;
- exports `platform/drvApplePMU/IOPMUADBController.h`;
- publishes the donor `IOPMUADBController` personality matching
  `IOProviderClass = AppleMacIODevice` and `IONameMatch = adb`;
- retains the single PPC32 build-policy constraint on the IOADBFamily KEXT.

No implementation source was edited to achieve this state.

## ApplePMU consumer contract

`IOPMUADBController::start()` dynamically waits for
`serviceMatching("ApplePMU")`; it does not include or link an ApplePMU
implementation class.

The source consumes exactly the later Apple PMU platform-function ABI already
mapped from published Apple clients:

- `registerForPMUInterrupts(mask, callback, caller)`;
- `deRegisterClient(caller, mask)`;
- `sendMiscCommand(parameterBlock)`, where the block carries command,
  send length/buffer, and reply length/buffer.

The isolated Snow-compatible reconstruction under
`historical/reconstructions/ApplePMU-snow-adapter/` implements those selectors
and the same parameter-block layout. This closes the **consumer-side**
source/API dependency. It does not promote that reconstruction into
`src/powerpc/` and does not claim PMU runtime availability.

The controller's ADB operations remain Apple's donor implementation: PMU ADB
autopoll enable/disable, reset, flush, read and write commands, synchronous
IOSyncer completion, environment/clamshell interrupt handling, and the
`IOADBController` superclass interface.

## Snow source boundary

The superclass and kernel interfaces used here remain represented by the active
Snow source graph:

- IOADBFamily's own donor-identical `IOADBController` and IOADB bus/device
  interfaces;
- Snow XNU `IOService::waitForService/serviceMatching/callPlatformFunction`;
- `IOSyncer`, IOLock, device-tree matching and platform-expert interfaces.

The ApplePMU attachment is a dynamic runtime/provider boundary rather than a
link-time dependency.

## Native qualification boundary

`tools/native-ioadbfamily-6-pmu-adb-ppc-build.sh` is the later Darwin 10
PowerPC compile/link gate. It builds the IOADBFamily KEXT from the restored
project with the Snow SDK and explicit PPC32 architecture, requires a thin PPC
KEXT executable, and records binary metadata. It does not load the KEXT,
attach ApplePMU, generate ADB traffic, or inject input events.

Accepted here:

- donor-identical `IOPMUADBController` implementation/header;
- restored donor source/header phases and IOKit personality;
- PPC32 IOADBFamily build policy;
- consumer-side Snow API and reconstructed ApplePMU platform-function contract.

Not claimed:

- native compilation/linking has run;
- the non-active ApplePMU reconstruction is promoted or loadable;
- ApplePMU matching/interrupt delivery succeeds;
- ADB reset/autopoll/read/write traffic succeeds;
- keyboard/mouse/button input is delivered;
- sleep/wake, clamshell or hardware behavior is validated.

No compilation, KEXT loading, ADB traffic, input mutation or hardware action is
performed on PowerPC-Darwin.org.
