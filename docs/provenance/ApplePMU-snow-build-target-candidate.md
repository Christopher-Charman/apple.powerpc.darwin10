# ApplePMU Snow non-active KEXT target candidate

## Status

**Non-active build metadata only.** This increment gives the isolated Snow
ApplePMU reconstruction an explicit PowerPC KEXT target and personality under
`historical/reconstructions/ApplePMU-snow-adapter/`.

It does **not** move ApplePMU into `src/powerpc/`, make it a canonical build
input, or claim compilation, linking, loading, sleep/wake or hardware success.

## Identity authority

The candidate preserves the ApplePMU identity already pinned by the source
reconstruction:

- bundle: `com.apple.driver.ApplePMU`
- runtime version: `2.5.6d2`
- `IOClass = ApplePMU`
- `IOProviderClass = AppleVIADevice`
- `IONameMatch = pmu`

The personality comes from Apple's historical PowerPC PMU configuration source
pinned in `SOURCE.json`. The Leopard runtime bundle/version is retained from
the pinned PowerDarwin kextstat capture. Neither source is used to invent
behavior absent from the reconstructed provider.

## Build-layout authority

The project follows two Apple-published PowerPC KEXT patterns already present
in the canonical tree.

### AppleKeyLargo-172.3.1

`src/powerpc/AppleKeyLargo-172.3.1/AppleKeyLargo.xcodeproj/project.pbxproj`
(blob `418232657055b06e33ba5fc207b75e9d374fc1d5`) establishes the Xcode
object-version-42 KEXT layout used here:

- `ARCHS = ppc`
- `VALID_ARCHS = ppc`
- `_BIG_ENDIAN`
- `KERNEL_MODULE = YES`
- `MODULE_IOKIT = YES`
- KEXT preprocess/postprocess phases
- `$(SYSTEM_LIBRARY_DIR)/Extensions` install path

Its standalone Info.plist
(blob `cddfad4cbcbe38174327d9159450f40df6830bcd`) supplies the canonical
PowerPC KEXT plist structure.

### AppleCuda-110.0.2

`src/powerpc/AppleCuda-110.0.2/AppleCuda.pbproj/project.pbxproj`
(blob `ee4f90fe118f90cfdcd74bb9d8140e998e081706`) is the closer
AppleVIADevice platform-controller sibling. It corroborates the ppc-only,
big-endian KEXT settings and the legacy kernel/KPI dependency family used by
the candidate.

The candidate deliberately omits `com.apple.iokit.IOADBFamily` from its
bundle dependency list. Later Apple XNU makes `IOPMUADBController` an
**external consumer** of ApplePMU rather than a provider-side ApplePMU
component. The reconstructed provider therefore must not regain the obsolete
internal ADB dependency merely by copying AppleCuda metadata.

## Provider source phase

The non-active Xcode target contains exactly the later provider-side source
components identified by Apple's later XNU file layout:

1. `pmu.cpp`
2. `ApplePMUUserClient.cpp`
3. `IOPMURTCController.cpp`
4. `IOPMUPwrController.cpp`
5. `IOPMUPowerSource.cpp`

The historical donor files `IOPMUADBController.cpp` and
`IOPMUNVRAMController.cpp` remain in the reconstruction directory for
provenance only and are absent from the target.

## Candidate bundle dependencies

The initial target copied AppleCuda's older `com.apple.kernel.6.0`
dependency. Snow XNU's own symbol-set Makefile establishes that System6.0 is
**not built for PPC**, so that dependency is not valid authority for the Snow
PowerPC target.

Snow's export lists instead establish the candidate's current dependency
surface:

- `com.apple.kpi.iokit = 8.0.0` — exports `IOPMPowerSource`,
  `IOPMPowerSourceList`, `IOWorkLoop`, `IOTimerEventSource`, root-domain
  symbols, and the PowerPC `receivePowerNotification` entry point;
- `com.apple.kpi.libkern = 8.0.0`;
- `com.apple.kpi.mach = 8.0.0`;
- `com.apple.kpi.private = 8.0` — required because `IOPlatformExpert` is
  exported from Snow's Private symbol set, not the public IOKit set.

Apple's Snow `IOPCIFamily-144` plist independently demonstrates the
`com.apple.kpi.private = 8.0` dependency pattern. `com.apple.kernel.6.0`
and `com.apple.iokit.IOADBFamily` are deliberately absent.

This remains a **linker-preflight dependency candidate**, not a successful
link claim. The PowerPC toolchain must still verify the complete unresolved
symbol set.

## Compile-preflight correction

Source-level review of the now-explicit target exposed one parser-blocking
reconstruction defect before any PowerPC compiler was invoked:
`pmumisc.h` had added `kPMUpowerUpEvents = 0x8F` without the comma required
before the following `kPMUsoundSet` enumerator. The candidate now restores that
separator and regression coverage locks the `0x8F -> 0x90` enum boundary.

This is deliberately recorded as **compile preflight**, not compilation. The
PowerPC compiler/linker has not yet accepted the target.

## Remaining boundary

Creating the project does not resolve the distinct scheduled-power-on/startup
timer wire protocol. That remains separate from the already reconstructed wake
timer.

The next acceptance sequence is:

1. keep the target non-active and outside `src/powerpc/`;
2. run source/build compatibility validation with the later PowerPC toolchain;
3. repair any compiler/linker-visible Snow API or dependency mismatches from
   source evidence;
4. resolve scheduled power-on independently if authoritative PMU evidence is
   recovered;
5. only then consider active-source promotion and PowerPC hardware validation.

