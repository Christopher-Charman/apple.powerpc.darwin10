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


## Follow-on platform/monitor promotion — 18 December 2026

The target-specific boundary above records the earlier IOPlatformFunction-only
acceptance point and is retained as historical evidence. Subsequent Snow API
review now accepts the runtime KEXT graph built by the main project target:
`AppleMacRISC2PE`, `IOPlatformFunction`, `Portable_PlatformMonitor`,
`PB5_1_PlatformMonitor`, `Portable2003_PlatformMonitor` and
`Portable2004_PlatformMonitor`.

Every implementation/header blob remains identical to the immutable
`3f27ade4fda1d317cd8e38fd9ac78594a6d89cb8` donor. Only the Xcode project is
changed: the accepted targets explicitly select/validate `ppc`. `PFParse`
remains excluded because it is a standalone PBXToolTarget rather than a
main-target dependency.

The current working tree is
`5c9a9a84d54c80ae4718416b1e7e3875f379dfb0`. The Snow review, target graph,
provider contracts, runtime boundaries and native qualification gate are
recorded in
`docs/provenance/AppleMacRISC2PE-187.0.5-platform-monitors-snow-source.md`.
