# ApplePMU native PowerPC compile/link gate

## Status

**Prepared, not yet executed.** The repository now contains a guarded native
build harness at `tools/native-applepmu-ppc-build.sh`.

The harness is intended for an owned PowerPC Mac after it is attached to the
homelab. It does not run in repository CI and it cannot treat an amd64
cross-build as Darwin/KEXT acceptance.

## Host gate

The harness refuses to run unless all of the following are true:

- kernel is Darwin;
- Darwin major version is 10;
- `uname -p` is `powerpc` or `powerpc64`;
- `git`, `xcodebuild`, `file`, `lipo`, `otool`, `nm` and `shasum` are
  available.

This mirrors the repository's existing
`tools/native-ppc-darwin10-smoke.sh` acceptance boundary.

## Build action

The harness builds only the isolated non-active ApplePMU project:

`historical/reconstructions/ApplePMU-snow-adapter/ApplePMU.xcodeproj`

with:

- target `ApplePMU`;
- configuration `Development`;
- `ARCHS=ppc`;
- `VALID_ARCHS=ppc`;
- `MACOSX_DEPLOYMENT_TARGET=10.6`;
- isolated per-run `OBJROOT` and `SYMROOT`.

It then requires an `ApplePMU.kext/Contents/MacOS/ApplePMU` executable,
checks that `lipo -info` reports a thin `ppc` binary, records the Mach-O
header with `otool -hv`, and captures undefined symbols with `nm -u`.

## Evidence retained

Each run preserves an evidence directory containing:

- source Git revision and host/toolchain information;
- complete `xcodebuild` output;
- `file`, `lipo` and `otool` inspection output;
- undefined-symbol inventory;
- binary SHA-1;
- an explicit result file.

A successful harness run is evidence only for **native PPC compile/link plus
Mach-O architecture qualification**.

## Deliberate stop boundary

The harness contains no `kextload` or `kextutil` invocation and records:

- `load_test=not_performed`;
- `hardware_runtime=not_performed`.

KEXT loading, PMU attachment, sleep/wake, RTC, battery, ADB/I2C/PC Card and
scheduled-power behavior remain later hardware-validation stages.

## Regression

`tests/test_native_applepmu_ppc_build_harness.py` verifies the native-host
guard, target/build parameters, Mach-O inspection, evidence retention and the
absence of any KEXT-load action. The source-graph workflow runs that regression
without executing the native build.
