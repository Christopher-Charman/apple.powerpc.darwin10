# ApplePMU Snow power-controller reconstruction candidate

## Status

**Non-active reconstruction source.** This record closes the source-level
`IOPMUPwrController` environment/power-source lifecycle inside
`historical/reconstructions/ApplePMU-snow-adapter/`. It does not promote an
ApplePMU KEXT into `src/powerpc/`, and it makes no compile, link, load,
sleep/wake or hardware claim.

## Authority boundary

The reconstruction keeps the source hierarchy explicit.

1. **Apple historical PMU source** establishes the provider-side
   `IOPMUPwrController` relationship and the PMU transport.
2. **Snow XNU** is authority for `IOPlatformExpert::numBatteriesSupported()`,
   `IOPMPowerSourceList`, `IOPMPowerSource`, the deprecated PowerPC
   environment-event masks, and root-domain power notifications.
3. **Snow PowerManagement** is authority for the service lifecycle used by
   battery providers: create, `attach()`, `start()`,
   `registerService()`, publish state, then notify through
   `IOPMPowerSource::updateStatus()`.
4. Pinned **OpenDarwin/XPostFacto OpenPMU** is behavioral evidence only for the
   later closed ApplePMU controller: deriving source count from the platform
   expert, registering for `kPMUenvironmentInt`, publishing
   `AppleExtSwitchBootState`, reacting to lid/AC/front-panel/battery events,
   and re-reading PMU battery state. It is not Snow source authority.

Pinned OpenPMU evidence:

- repository: `OpenDarwin-CVS/XPostFacto`
- commit: `1803de6542e90ac878fd99aa808b15449a124fb4`
- `Extensions/OpenPMU/OpenPMUPwrController.cpp`:
  `ad3eba3197d8e6b6e1421b947dbd65c23f1b7115`
- `Extensions/OpenPMU/OpenPMUPwrController.h`:
  `e7e9a8eecaf63c667cf2714d024c89e8a343f0b4`

Snow Apple authority used by this increment includes:

- `src/powerpc/xnu-1504.15.3/iokit/IOKit/IOPlatformExpert.h`
  (`f75a3e3ab834d388d0bcfbab6713be900327d8a6`)
- `src/powerpc/xnu-1504.15.3/iokit/IOKit/pwr_mgt/IOPMPowerSourceList.h`
  (`cb1c8ea37e387081e2a1b93c2707d91b3237cc0f`)
- `src/powerpc/xnu-1504.15.3/iokit/Kernel/IOPMPowerSourceList.cpp`
  (`a933ebf767eea42c866e5c98967e8f28088dd663`)
- `src/powerpc/xnu-1504.15.3/iokit/IOKit/pwr_mgt/IOPMPowerSource.h`
  (`ed6891819eb766ec46b9842ebc735723839a85b4`)
- `src/powerpc/xnu-1504.15.3/iokit/IOKit/pwr_mgt/IOPMDeprecated.h`
  (`3bee01a3b0908c2183e67bbcd1cc1620dbfe1b99`)
- `src/powerpc/PowerManagement-211.14/AppleSmartBatteryManager/AppleSmartBatteryManager.cpp`
  (`e6942264eb3eed3cfee3ba10f71db54e7f1f4bbd`)
- `src/powerpc/PowerManagement-211.14/BatteryFaker/Kext/BatteryFakerKEXT.cpp`
  (`caee0c099bd89627c1f22ab79c8243a8a11618b1`)

## Reconstructed lifecycle

The candidate power controller now:

- is an `IOService` child of ApplePMU;
- asks Snow's platform expert for the supported battery count;
- bounds PMU selectors to **1 and 2**, because those are the selectors exposed
  by Apple's published historical PMU battery path rather than inventing
  additional wire identities;
- creates the already-bounded reconstructed ApplePMUPowerSource objects, each a distinct subclass of Snow's public IOPMPowerSource;
- attaches, starts and registers each source using Snow's own battery-provider
  lifecycle;
- performs an initial state publication and subsequent
  `IOPMPowerSource::updateStatus()` calls;
- registers for the later ApplePMU `kPMUenvironmentInt` callback contract;
- relies on the reconstructed provider registry to OR registered later-client
  masks into Apple's historical PMU interrupt baseline and reprogram the
  hardware through `kPMUSetModem1SecInt`;
- reads `kPMUreadExtSwitches` and publishes
  `AppleExtSwitchBootState` on the platform expert;
- reports clamshell transitions through Snow's `kIOPMClamshellClosed` /
  `kIOPMClamshellOpened` notifications so the root domain owns desktop-mode
  and closed-lid sleep policy;
- forwards front-panel presses as `kIOPMPowerButton`, preserving Snow's
  power-button policy and doze-wake behavior;
- defers AC/battery source refreshes onto a dedicated controller workloop,
  because the PMU interrupt callback itself runs synchronously on ApplePMU's
  transport workloop and `updateStatus()` issues synchronous PMU commands;
- reports `kIOPMPowerEmergency` only after that deferred refresh proves all
  installed PMU batteries unavailable/depleted;
- deregisters its PMU interrupt client and tears down its deferred workloop and
  child power sources
  when stopped.

ApplePMU now constructs, attaches and starts this controller after its RTC
interface. The controller remains part of the non-active reconstruction tree;
it is not an accepted build input.

## Deliberate boundaries

This increment does **not**:

- infer an `AutoPowerSeconds`/startup-timer PMU wire command;
- infer G3-era one-second environment polling as a Snow G4/G5 requirement;
- implement private `AutoPowerPriv` hardware programming;
- invent battery selectors beyond the two Apple-published PMU slots;
- infer `ExternalChargeCapable` from non-Apple flag interpretations;
- promote ApplePMU into `src/powerpc/`;
- create an active KEXT target/personality;
- claim compilation or PowerPC runtime validation.

The remaining provider-source frontier is therefore narrower: recover the
distinct scheduled power-on/startup timer mapping, then add an explicit
non-active Snow build target/personality and perform source/build compatibility
review before any active-source promotion.

## Validation

Regression coverage in
`tests/test_apple_pmu_snow_adapter_candidate.py` locks the controller's Snow
lifecycle, two-slot battery bound, environment callback, independent deferred
battery-refresh workloop, Snow clamshell/power-button/low-power notification
semantics, provider wiring, non-active location, authority metadata and the
still-unresolved scheduled-power-on boundary.
