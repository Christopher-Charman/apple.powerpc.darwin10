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

OpenDarwin/XPostFacto provides a later `OpenPMU` reconstruction at commit `1803de6542e90ac878fd99aa808b15449a124fb4`, path `Extensions/OpenPMU`. Its `OpenPMU.h` / `OpenPMU.cpp` expose the later client surface for `sendMiscCommand`, `registerForPMUInterrupts`, `deRegisterClient`, `sleepNow`, and `callPlatformFunction`, including the multi-client callback shape used by AppleI2C and the retained ADB/PC Card consumers.

That project is interface/behavioral evidence, not official Snow Leopard source authority. It is pinned by commit and blob identity in `SOURCE.json` and is not copied into the active system tree. It does not establish Snow's `setSpeedNow`, `cpuReset`, `prepareForSleep`, or `recoverFromSleep` semantics.

## Snow client contract and remaining boundary

The complete published-client map is recorded in
`docs/provenance/ApplePMU-snow-client-contract.md` and machine-readable form in
`SOURCE.json`.

The active source graph has direct ApplePMU/IOPMU dependencies beyond ADB and
PC Card:

- `IOI2CFamily-111.0.2/IOI2CControllerPMU`: `sendMiscCommand`;
- `AppleI2C-400.0.3/PPCI2CInterface`: `sendMiscCommand` plus PMU interrupt
  registration;
- `IOGraphics-392.1/IOFramebuffer`: `sendMiscCommand` for PPC clamshell
  state;
- `AppleMacRISC4PE-204.0.9`: `IOPMU` resource plus `sleepNow` /
  `setSpeedNow` CPU transitions;
- accepted `AppleMacRISC2PE-187.0.5/MacRISC2CPU`: dynamic `ApplePMU` service
  match plus `sleepNow`, `setSpeedNow` and `cpuReset` platform functions;
- Snow `xnu-1504.15.3`: `prepareForSleep` / `recoverFromSleep` around the
  PPC processor-speed-change sleep transition;
- active `PowerManagement-211.14/pmconfigd`: legacy ApplePMU AutoWake /
  AutoPower interest messages.

`IOPCCardFamily-48/ApplePMUPCCardEject` is accepted source/API/build-policy working source for PPC32 and consumes the reconstructed interrupt-registration/deregistration plus `sendMiscCommand` ABI. `IOADBFamily-6/IOPMUADBController` is now likewise accepted as donor-identical PPC32 consumer source with its original source/header phases and personality restored. Both remain dynamically gated on ApplePMU provider availability; PC Card interrupt/eject behavior and PMU-backed ADB interrupt/traffic behavior remain native/runtime/hardware gates. MacRISC2CPU remains accepted source/build-policy working source with PMU-dependent runtime behavior provider-gated. There is no longer a preserved-but-unaccepted ApplePMU consumer target in the active source graph; the unresolved boundary is the provider itself.

`IOI2CDriveBayGPIO` is not an ApplePMU blocker: its ApplePMU fallback is
disabled inside Apple's source comment and its compiled interrupt path uses the
accepted `platform-drivebay-sense-<phandle>` IOPlatformFunction resource.

The historical xnu-1.1 driver already provides the ApplePMU service, PMU
transport, direct `sendMiscCommand`, RTC/NVRAM/ADB controller sources,
platform-expert RTC/halt hooks, and the underlying PMU command set. The
remaining reconstruction is the later provider ABI/lifecycle layer and its Snow
IOKit compatibility, not a PMU protocol implementation from scratch.

Before an active provider can be promoted, the later platform-function ABI,
`IOPMU` resource publication, multi-client interrupt fan-out, sleep/speed/reset
semantics, AutoWake/AutoPower behavior and Snow IOKit integration must be
reconciled without filling undocumented behavior by assumption.

## Acceptance boundary

This increment remains **historical donor recovery only**: no `src/powerpc/ApplePMU*` provider is created; no target that actively depends on ApplePMU is accepted by this record; no compilation/linking/KEXT-loading or hardware behavior is claimed. A5/Beta images and modern-MacPorts compatibility remain separate downstream evidence rather than source authority for this reconstruction.

The next canonical step is Snow API/ABI reconciliation of the provider surface, followed later by compilation and PowerPC hardware testing on the homelab.
