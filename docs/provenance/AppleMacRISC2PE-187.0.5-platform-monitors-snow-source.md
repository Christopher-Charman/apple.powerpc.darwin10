# AppleMacRISC2PE-187.0.5: accept the MacRISC2 platform/CPU and monitor targets for PPC32 source builds

## Source identity

The immutable Apple donor remains:

- tag: `AppleMacRISC2PE-187.0.5`;
- upstream commit: `a47009027ed6522bf20bf0c367519bfd0450d251`;
- donor tree: `3f27ade4fda1d317cd8e38fd9ac78594a6d89cb8`;
- tracked entries: 30.

The accepted working tree is `28284ca57517a9e8e3b1a117ea9c9a21311911ab`.
Every C/C++/header/resource blob remains byte-identical to the donor. The only
changed file is `AppleMacRISC2PE.xcodeproj/project.pbxproj`.

The project's embedded `IOPlatformFunction` target was accepted previously and
retains its original PPC-only settings.

## Accepted runtime target graph

The main `AppleMacRISC2PE` KEXT already carries `VALID_ARCHS = ppc` in
Development, Deployment and Default and retains `OTHER_CFLAGS = "-D_BIG_ENDIAN"`.
Its six compiled sources are:

- `IOPMSlotsMacRISC2.cpp`;
- `IOPMUSBMacRISC2.cpp`;
- `MacRISC2.cpp`;
- `MacRISC2CPU.cpp`;
- `UniN.cpp`;
- `IOPlatformMonitor.cpp`.

The main target has five explicit PBX target dependencies:
`IOPlatformFunction`, `Portable_PlatformMonitor`,
`PB5_1_PlatformMonitor`, `Portable2003_PlatformMonitor`, and
`Portable2004_PlatformMonitor`.

The four monitor KEXTs were source-complete PowerPC-era implementations but had
no explicit architecture constraint. Their Development, Deployment and Default
configurations now each add only:

```
VALID_ARCHS = ppc;
```

No implementation source is modified. `PFParse` is a separate host-side tool
target and is not promoted by this acceptance.

The replayable project delta is
`patches/AppleMacRISC2PE-187.0.5-platform-monitors-ppc.patch`.

## Snow Leopard API closure

The donor source's external interfaces remain represented in the active Snow
source graph:

- `MacRISC2PE : ApplePlatformExpert` uses Snow-retained platform-expert,
  device-tree, power-management and platform-function interfaces;
- `MacRISC2CPU : IOCPU` uses Snow PPC `proc_reg.h`,
  `machine_routines.h`, `ml_processor_register`, CPU lifecycle and
  root-domain power interfaces;
- slot power management uses active `IOPCIFamily-144` configuration-space
  accessors;
- KeyLargo and MPIC are dynamically resolved through the already active
  `AppleKeyLargo-172.3.1` and `AppleMPIC-1.5.3` services;
- UniN and the platform-monitor base implementation are compiled inside this
  same AppleMacRISC2PE target;
- the four monitor KEXTs subclass the same-project `IOPlatformMonitor` and use
  Snow IOService/work-loop/command-gate/root-domain contracts.

This is therefore a source/API/build-policy acceptance of the runtime KEXT graph,
not an inference from architecture metadata alone.

## ApplePMU runtime-provider boundary

`MacRISC2CPU` does not include or link an ApplePMU implementation class.
During `start()` it dynamically resolves:

```
waitForService(serviceMatching("ApplePMU"))
```

and retains the result as an `IOService`. PMU operations are issued through
`IOService::callPlatformFunction` using the selectors `sleepNow`,
`setSpeedNow`, and `cpuReset`.

Those three selectors are represented by the isolated Snow-compatible ApplePMU
reconstruction under `historical/reconstructions/ApplePMU-snow-adapter/`.
That provider remains non-active pending its native Darwin 10/PowerPC
compile/link gate and explicit promotion. Consequently this MacRISC2 increment
can close source/build-policy compatibility without claiming PMU-dependent
runtime closure.

## Acceptance boundary

Accepted here:

- donor-identical MacRISC2 platform/CPU implementation source;
- donor-identical platform-monitor implementation source;
- main target's existing PPC-only build policy;
- explicit PPC-only policy for all four monitor target configurations;
- Snow source/API compatibility for the represented dependency graph.

Not claimed:

- native compilation or linking;
- KEXT loading or personality matching;
- ApplePMU runtime availability;
- CPU bring-up/SMP/IPI behavior;
- sleep/wake, CPU-speed or voltage transitions;
- platform-monitor thermal/power policy;
- PCI/AGP/device-tree hardware behavior.

No compilation or hardware action is performed on PowerPC-Darwin.org.


## Follow-on architecture hardening — 18 December 2026

This document remains the historical PR #463 acceptance record for active tree
`28284ca57517a9e8e3b1a117ea9c9a21311911ab`. A separate follow-on hardening
advances the cumulative active tree to
`5c9a9a84d54c80ae4718416b1e7e3875f379dfb0` by adding only
`ARCHS = ppc` to Development/Deployment/Default for all six already accepted
runtime KEXT targets. Existing `VALID_ARCHS = ppc` settings are retained;
implementation/header/resource blobs remain donor-identical and `PFParse`
remains excluded.

See
`docs/provenance/AppleMacRISC2PE-187.0.5-explicit-ppc-arch.md`.
