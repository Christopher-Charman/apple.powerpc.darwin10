# AppleMacRISC2PE-187.0.5: materialize the IOPlatformFunction dependency target

## Source identity

The active project at `src/powerpc/AppleMacRISC2PE-187.0.5/` is byte/mode-identical to the immutable Leopard donor:

```
tag AppleMacRISC2PE-187.0.5
commit a47009027ed6522bf20bf0c367519bfd0450d251
tree 3f27ade4fda1d317cd8e38fd9ac78594a6d89cb8
```

No Apple source is modified by this promotion.

The whole Apple OSS project is materialized because the required `IOPlatformFunction` KEXT is a target embedded in the AppleMacRISC2PE project rather than a separately published source project. This **does not** mean every target in AppleMacRISC2PE has been accepted for Snow Leopard.

## Concrete Snow Leopard dependency closure

The active Snow Leopard source graph contains consumers of:

```
com.apple.driver.IOPlatformFunction
```

including:

- `AppleHWSensor-193`;
- `IOI2CFamily-111.0.2`.

Before this promotion, those consumers existed in `src/powerpc/` but no implementation source for the bundle existed there.

The recovered AppleMacRISC2PE project contains an explicit `IOPlatformFunction` KEXT target:

- bundle identifier `com.apple.driver.IOPlatformFunction`;
- bundle version `1.8.7d5`;
- `VALID_ARCHS = ppc`;
- `OTHER_CFLAGS = "-D_BIG_ENDIAN"`;
- source units `IOPlatformFunction.cpp` and `IOPlatformFunctionDriver.cpp`;
- root-required personality `IOPlatformFunctionDriver` matching `IOPlatformFunctionNub`.

The implementation includes the platform-function parser/iterator used by Snow source, including `kCommandMaskandCompare`, `withPlatformDoFunction`, command iteration and resource publication.

## Header/API continuity

The active Snow `AppleHWSensor` and `IOI2CFamily` sources carry the same IOPlatformFunction class model and parser command API. The reviewed public class/iterator methods match the recovered implementation, including function construction, matching, command flags/handles, iterator creation and `getNextCommand`.

This closes a source dependency; it does not prove every consumer or producer builds together.

## Target-specific acceptance boundary

Only the embedded `IOPlatformFunction` target is accepted by this review as dependency source.

The same materialized Apple OSS project also contains:

- `AppleMacRISC2PE`;
- `PFParse`;
- `Portable_PlatformMonitor`;
- `PB5_1_PlatformMonitor`;
- `Portable2003_PlatformMonitor`;
- `Portable2004_PlatformMonitor`.

Those targets remain donor-derived and **unaccepted** pending their own Snow Leopard KPI, power-management, user-client, matching and hardware review. Their presence under the project path is source materialization, not implicit promotion acceptance.

No compilation, KEXT loading, platform-function execution, power-management mutation or hardware validation is performed on PowerPC-Darwin.org.


## Follow-on project acceptance — 18 December 2026

The target-specific boundary above records the state when IOPlatformFunction was first
materialized and is retained as historical provenance. A later review accepts the
AppleMacRISC2PE platform/CPU source and its four bundled platform-monitor KEXTs at
source/API/build-policy level. The implementation/header blobs remain donor-identical;
only the Xcode project changes, adding explicit `VALID_ARCHS = ppc` to the
Development/Deployment/Default configurations of the four monitor targets.

That follow-on does not promote the non-active ApplePMU reconstruction. MacRISC2CPU
discovers `ApplePMU` dynamically as an `IOService` and uses named platform
functions (`sleepNow`, `setSpeedNow`, `cpuReset`), so PMU-dependent runtime
behavior remains a separate provider gate.
