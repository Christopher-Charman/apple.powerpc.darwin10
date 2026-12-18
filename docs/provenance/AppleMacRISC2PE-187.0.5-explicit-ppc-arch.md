# AppleMacRISC2PE-187.0.5: explicit PPC architecture selection follow-on

## Historical acceptance preserved

PR #463 accepted the MacRISC2 platform/CPU KEXT and four bundled platform-monitor
KEXTs at source/API/build-policy level. Its accepted active tree is
`28284ca57517a9e8e3b1a117ea9c9a21311911ab`; its patch, manifest, provenance
and regressions remain historical records of that exact acceptance point.

This follow-on does not reinterpret or replace PR #463. It hardens the already
accepted runtime target graph by removing host/default architecture ambiguity.

## Cumulative active source identity

The immutable Apple donor remains
`src/releases/10.5.8/AppleMacRISC2PE-187.0.5/`, tree
`3f27ade4fda1d317cd8e38fd9ac78594a6d89cb8`.

The cumulative active tree becomes
`5c9a9a84d54c80ae4718416b1e7e3875f379dfb0`.

Every implementation/header/resource blob remains donor-identical. The only
changed file remains `AppleMacRISC2PE.xcodeproj/project.pbxproj`.

## Follow-on build-policy mutation

PR #463 left all six accepted runtime targets with explicit
`VALID_ARCHS = ppc`, while only the donor's main target and IOPlatformFunction
had that validation before promotion. It did not explicitly select the build
architecture.

This follow-on adds only `ARCHS = ppc` to Development, Deployment and Default
for each already accepted runtime target:

- `AppleMacRISC2PE`;
- `IOPlatformFunction`;
- `Portable_PlatformMonitor`;
- `PB5_1_PlatformMonitor`;
- `Portable2003_PlatformMonitor`;
- `Portable2004_PlatformMonitor`.

The standalone host-side `PFParse` PBXToolTarget remains untouched.

The resulting policy mirrors the accepted MacRISC4 convention: the runtime KEXT
targets both explicitly **select** and **validate** PPC.

## Reproducibility

`patches/AppleMacRISC2PE-187.0.5-explicit-ppc-arch.patch` is a cumulative
donor-to-current patch. It intentionally includes PR #463's monitor
`VALID_ARCHS` additions as well as this follow-on's `ARCHS` additions so a
reviewer can reproduce the final active project directly from the immutable
10.5.8 donor.

`patches/AppleMacRISC2PE-187.0.5-explicit-ppc-arch.json` records both the
prior acceptance tree and the cumulative current tree.

## Native qualification gate

The existing `tools/native-applemacrisc2pe-ppc-build.sh` is hardened rather
than duplicated. It now explicitly pins the Snow SDK/deployment target, builds
the main Deployment target as PPC, and requires emitted executables for all six
accepted KEXTs:

- AppleMacRISC2PE;
- IOPlatformFunction;
- Portable_PlatformMonitor;
- PB5_1_PlatformMonitor;
- Portable2003_PlatformMonitor;
- Portable2004_PlatformMonitor.

Each emitted executable must inspect as thin PPC. The gate does not load a KEXT.

## Runtime boundary

ApplePMU remains a non-active runtime provider. MacRISC2CPU's `sleepNow`,
`setSpeedNow` and `cpuReset` contract is source-closed, but PMU attachment,
sleep/wake, processor-speed/voltage transitions and hardware behavior remain
outside this build-policy increment.

No native compile/link, KEXT load, platform-function execution, thermal policy,
sleep/wake or hardware result is claimed.
