# ApplePMU historical donor recovery

## Objective

Recover source evidence for the unresolved PowerPC PMU provider without substituting a community image or a non-Snow implementation into the canonical 10.6.8 base-system tree. This advances dependency closure only; it does **not** promote an ApplePMU KEXT under `src/powerpc/`.

## Apple-origin implementation lineage

A scoped immutable extract of `xnu-1.1/iokit/Drivers/platform/drvApplePMU` is retained at `historical/donors/ApplePMU-xnu-1.1/`. It is pinned from `neozeed/Darwin_1.0` commit `1fa6ce3b7e7926a8dbb73ea754e891b346407f04`; the source headers carry Apple's APSL 1.1 notice. The extract includes the `ApplePMU : IOService` service, PMU command transport, and ADB/RTC/NVRAM/power-controller sources. `SOURCE.json` records every source blob identity.

This is historical Apple implementation source, not evidence that xnu-1.1 code can be compiled or loaded unchanged on Snow Leopard.

## Later public XNU boundary

Publicly mirrored later XNU history retains `IOPMUADBController` in the inspected `drvApplePMU` path through xnu-123.5, xnu-201 and xnu-344.49, but the inspected path no longer contains the source-complete `ApplePMU` service implementation. Pinned evidence commits are `bacc852d2bb012d1cc6caae6c645b7a105273237`, `3687894cd35c25d4398aaf1e04bf5ccdf7857c4f`, and `8fdb746a298ff2950be8a532b97152230559fb56`.

The earlier shorthand that ApplePMU source was simply “unavailable” is therefore too broad: historical Apple implementation source exists, while a source-complete Leopard/Snow release-generation provider has not been recovered from the public Apple release graph.

## Interface-reconstruction evidence

OpenDarwin/XPostFacto provides a later `OpenPMU` reconstruction at commit `1803de6542e90ac878fd99aa808b15449a124fb4`, path `Extensions/OpenPMU`. Its `OpenPMU.h` / `OpenPMU.cpp` expose the later client surface: `sendMiscCommand`, `registerForPMUInterrupts`, `deRegisterClient`, and `callPlatformFunction`.

That project is interface/behavioral evidence, not official Snow Leopard source authority. It is pinned by commit and blob identity in `SOURCE.json` and is not copied into the active system tree.

## Consumers and remaining boundary

The donor evidence remains relevant to the PMU-backed `IOPMUADBController`
path in `IOADBFamily-6` and `ApplePMUPCCardEject` in
`IOPCCardFamily-48`.

`IOI2CDriveBayGPIO` is no longer an ApplePMU acceptance blocker. Direct review
of Apple's published `AppleGPIO-131.0.0` source shows that the ApplePMU
registration path in `IOI2CDriveBayMGPIO.cpp` is disabled inside a source
comment. The compiled path uses the device-tree
`platform-drivebay-sense-<phandle>` IOPlatformFunction resource instead.
That target is tracked by its AppleGPIO provenance record rather than by this
provider-recovery boundary.

Before an active ApplePMU provider can be promoted for the remaining consumers,
the historical implementation and later interface evidence must be reconciled
against Snow Leopard IOKit, power-management, VIA/platform-expert, interrupt,
workloop and client-call contracts, with any adaptation isolated and reviewable.

## Acceptance boundary

This increment remains **historical donor recovery only**: no `src/powerpc/ApplePMU*` provider is created; no target that actively depends on ApplePMU is accepted by this record; no compilation/linking/KEXT-loading or hardware behavior is claimed. A5/Beta images and modern-MacPorts compatibility remain separate downstream evidence rather than source authority for this reconstruction.

The next canonical step is Snow API/ABI reconciliation of the provider surface, followed later by compilation and PowerPC hardware testing on the homelab.
