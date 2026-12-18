# AppleMacRISC2PE-187.0.5: Snow PPC32 platform and monitor closure

## Source identity

The immutable Leopard donor remains `src/releases/10.5.8/AppleMacRISC2PE-187.0.5/`, Apple tag `AppleMacRISC2PE-187.0.5`, source tree `3f27ade4fda1d317cd8e38fd9ac78594a6d89cb8`.

The accepted Snow working tree is `5c9a9a84d54c80ae4718416b1e7e3875f379dfb0`. Every implementation/header blob remains donor-identical. The only delta is `AppleMacRISC2PE.xcodeproj/project.pbxproj`.

## Accepted runtime target set

This increment accepts the runtime KEXT graph built by the main project target:

- `AppleMacRISC2PE` — platform expert, MacRISC2 CPU, UniN, slot/USB PM and common platform-monitor code;
- `IOPlatformFunction` — previously accepted Snow dependency, now given explicit `ARCHS = ppc` as part of the aggregate runtime graph;
- `Portable_PlatformMonitor`;
- `PB5_1_PlatformMonitor`;
- `Portable2003_PlatformMonitor`;
- `Portable2004_PlatformMonitor`, including its legacy `Portable2004Client` IOUserClient path.

The main target has PBX dependencies on IOPlatformFunction and all four monitor KEXTs and copies the monitor products into the package. `PFParse` is a separate PBXToolTarget and is not a main-target dependency; it remains outside this runtime acceptance.

## Snow API continuity

Direct review against active Snow XNU confirms the platform/CPU surface remains present: `ApplePlatformExpert::platformAdjustService` and `callPlatformFunction`, the `IOCPU` PPC lifecycle, IOService power-management APIs, PPC machine routines, and the PPC legacy IOUserClient `getTargetAndMethodForIndex` ABI used by Portable2004Client.

Concrete provider calls also close against active source:

- `AppleKeyLargo-172.3.1` exposes the KeyLargo platform-function symbols used by MacRISC2CPU for power supply, time-base/register state and I/O transitions;
- `AppleMPIC-1.5.3` exposes the MPIC provider/vector/sleep/IPI platform-function contract consumed by MacRISC2CPU;
- Snow `IOGraphics-392.1` retains `kIOFBLowPowerAggressiveness`, used by all portable monitor policies.

The separately reconstructed ApplePMU client contract explicitly records MacRISC2CPU's `sleepNow`, `setSpeedNow` and `cpuReset` calls. That establishes the required provider ABI; it does not promote or runtime-qualify ApplePMU.

## Build-policy correction

Apple's main MacRISC2PE and IOPlatformFunction configurations already constrained `VALID_ARCHS = ppc`, but did not explicitly select the build architecture. The four monitor targets had neither `ARCHS` nor `VALID_ARCHS`.

The active project now:

- adds `ARCHS = ppc` to Development/Deployment/Default for AppleMacRISC2PE and IOPlatformFunction;
- adds `ARCHS = ppc` and `VALID_ARCHS = ppc` to Development/Deployment/Default for each of the four monitor KEXTs;
- leaves PFParse untouched.

No C/C++/header source is changed.

## Runtime boundaries

Source/API/build-policy closure does not establish model-level runtime correctness. ApplePMU remains non-active pending its native PowerPC gate and explicit promotion. IOPlatformPlugin-resource behavior, sleep/wake, MPIC/IPI transitions, processor speed/voltage changes, clamshell/thermal policy, USB/slot power trees and hardware matching remain native/hardware validation work.

## Reproducibility and native gate

`patches/AppleMacRISC2PE-187.0.5-platform-monitors-ppc.patch` replays against the immutable 10.5.8 donor. `tools/native-macrisc2pe-187.0.5-ppc-build.sh` builds the main Deployment target on Darwin 10 PowerPC, verifies the main, IOPlatformFunction and four monitor KEXT executables as thin PPC, and does not load them.

No compile, link, KEXT-load, sleep/wake, DFS, thermal or hardware result is claimed by this source increment.
