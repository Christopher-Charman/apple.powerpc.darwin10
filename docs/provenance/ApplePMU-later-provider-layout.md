# ApplePMU later provider component layout

## Objective

Reconcile the non-active ApplePMU reconstruction with Apple's later PowerPC
component layout before creating a Snow Leopard build target. This record does
not promote the provider into `src/powerpc/` and does not claim compilation,
linking, KEXT loading or hardware behavior.

## Apple XNU component split

Apple's later XNU file list is pinned from `neozeed/OSX_10_0` commit
`4eddb25c0061339f5c022815a17911020d174d38`,
`xnu-123.5/iokit/conf/files.ppc`, blob
`4a56a7717f6007eef25f381d0426573e5071aacb`.

It establishes three distinct states:

- `IOPMUADBController.cpp` remains open and active as a separate component;
- the closed provider-side files are represented by `ApplePMU.cpp`,
  `ApplePMUUserClient.cpp`, `IOPMURTCController.cpp`,
  `IOPMUPwrController.cpp` and `IOPMUPowerSource.cpp`;
- `IOPMUNVRAMController.cpp` is explicitly disabled while the independent
  NVRAM family/driver remains active.

This supersedes the Darwin 1.0 implementation topology in which ApplePMU
privately constructed ADB and NVRAM controller children.

## ADB boundary

The separately published later `IOPMUADBController` is retained immutably under
`src/releases/10.5.8/IOADBFamily-6/platform/drvApplePMU/` and is now also
active, donor-identical PPC32 working source under
`src/powerpc/IOADBFamily-6/platform/drvApplePMU/`. It waits for
`serviceMatching("ApplePMU")` and consumes the later platform functions
`registerForPMUInterrupts`, `deRegisterClient` and `sendMiscCommand`.
Its source/header phases and original personality are restored by the
IOADBFamily consumer acceptance; provider attachment and ADB traffic remain
runtime/native gates.

The reconstruction therefore does not create an internal
`IOPMUADBController`. The existing mask/payload dispatcher in the candidate
is the provider-side interface used by the external controller. The historical
ADB callback machinery remains inert compatibility code until a later cleanup
is justified; it is not a provider child.

## NVRAM boundary

The historical `IOPMUNVRAMController` is not promoted or ported. Apart from
being disabled by the later Apple file list, its Darwin-era interface predates
Snow's active `IONVRAMController` contract. Snow's independent NVRAM stack
remains the authoritative provider.

## Provider-side classes still to close

RTC remains provider-side and the reconstructed ApplePMU continues to create
its historical `IOPMURTCController` so the retained platform-expert RTC path
and scheduled-wake reconstruction have a clock source.

The later provider also contained a power controller and
`IOPMUPowerSource`. Their closed Apple implementations have not been
recovered. A Snow-compatible non-active reconstruction now exists for both
pieces: Apple historical source remains PMU protocol/provider authority; Snow
XNU and PowerManagement define the power-source/service lifecycle; and pinned
OpenDarwin/XPostFacto code is used only as behavioral evidence for later closed
environment-controller details.

## Personality and runtime identity

Apple's APSL Darwin 1.0 `KernelConfigTables.cpp`, commit
`1fa6ce3b7e7926a8dbb73ea754e891b346407f04`, blob
`b27871aeea8b56304c681f72229513b175a370f9`, gives the source-authoritative
service personality:

- `IOClass = ApplePMU`
- `IOProviderClass = AppleVIADevice`
- `IONameMatch = pmu`

A Leopard runtime capture, retained only as binary/runtime metadata evidence,
reports bundle `com.apple.driver.ApplePMU` version `2.5.6d2`. It is not
used as source authority.

## Current build-candidate boundary

The provider-side source set is now bounded to the reconstructed
`pmu.cpp`, `ApplePMUUserClient.cpp`, and `IOPMURTCController.cpp` plus
their required headers/protocol tables. The historical ADB, NVRAM and power
controller files remain present for provenance but are not treated as provider
build inputs.

The later power-source/power-controller lifecycle, non-active KEXT target and
the distinct scheduled power-on/startup-timer mapping are now represented in
the isolated reconstruction. The startup protocol is pinned from Apple's
NewWorld via-pmu-99 and via-pmu-2000 Power Manager plugins; it remains
separate from the PMU wake timer.

The remaining acceptance boundary is native PowerPC compile/link validation,
followed by explicit active-source promotion and hardware/runtime validation.
No active provider, compilation, link, KEXT-load or hardware result is claimed.
