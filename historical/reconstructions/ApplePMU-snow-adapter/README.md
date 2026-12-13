# ApplePMU Snow adapter reconstruction candidate

**Status: non-active reconstruction source.**

This directory is deliberately outside `src/powerpc/`. Nothing here is an
accepted Snow Leopard build input yet, and no compile, link, KEXT-load,
sleep/wake, processor-speed, or hardware result is claimed.

## Objective

Adapt Apple's pinned, source-complete Darwin 1.0/xnu-1.1 ApplePMU transport to
the later provider ABI consumed by Apple's published Leopard/Snow PowerPC
sources, while preserving the historical PMU wire implementation rather than
replacing it with a new driver.

The base files come from
`historical/donors/ApplePMU-xnu-1.1/`. All copied donor files remain
donor-identical except `pmu.cpp`, `pmupriv.h`, and `pmumisc.h`.
`ApplePMUUserClient.cpp/.h` are reconstruction files derived from the
compatibility behavior Apple publishes in Snow's `AppleCuda-110.0.2`.

## Implemented candidate delta

The candidate now supplies the mapped later service contract:

- publishes `IOPMU` while retaining the historical `PMU Driver` resource;
- bridges the published `sendMiscCommand` parameter block to Apple's original
  synchronous PMU transport;
- supports multi-client `registerForPMUInterrupts` /
  `deRegisterClient`;
- strips the historical interrupt-mask byte before invoking later callbacks,
  passing that byte separately as the callback mask;
- implements `sleepNow` as Apple's `0x7F` request with the four-byte
  `MATT` signature and waits for the `0x70` sleep acknowledgement;
- implements `cpuReset` using Apple's historical `0xD0` reset command;
- implements `setSpeedNow(0|1)` as the corroborated PowerMac PMU
  `0x7D + "WOOF" + selector` transaction. Apple's own MacRISC2 caller defines
  selector 0 as fast/high and 1 as slow/low;
- implements `prepareForSleep` / `recoverFromSleep` as an unsolicited-PMU
  CB1 interrupt bracket while leaving the shift-register command path available
  for the speed transaction.

The CPU/platform low-level sleep/reset transition is intentionally **not**
moved into ApplePMU. Apple's MacRISC2 caller and Snow XNU already perform that
transition around the provider calls.

## Later provider component split

Apple's later PowerPC XNU file list changes the provider topology from the
Darwin 1.0 donor:

- `IOPMUADBController` remains open and separate; it waits for
  `ApplePMU` and consumes the provider platform-function ABI;
- the historical `IOPMUNVRAMController` is explicitly disabled while the
  independent NVRAM stack remains active;
- RTC, power-controller and power-source functionality remain on the closed
  ApplePMU provider side.

The candidate therefore no longer instantiates private ADB or NVRAM controller
children. The external later ADB controller can consume the candidate's
mask/payload dispatcher, while RTC remains provider-side. Bounded Snow reconstructions of the later
power-source and power-controller classes are now present but remain unwired
non-active candidate source. See
`docs/provenance/ApplePMU-later-provider-layout.md`.

## Snow power-source reconstruction

The later closed provider also contains `IOPMUPowerSource`. A bounded
non-active reconstruction is now present as `IOPMUPowerSource.cpp/.h`.

Apple's historical PMU source remains protocol authority for
`kPMUGetSOB` and its response families; Snow XNU's public
`IOPMPowerSource` and Snow's AppleSmartBattery source define the publication
API. Pinned OpenPMU power-source code is used only to interpret later closed
response fields/flags.

The candidate validates response lengths, decodes formats 3/4/5, makes PMU
current signedness explicit, publishes installed/AC/charging/capacity/current/
voltage/time state through Snow setters, rebuilds legacy `IOBatteryInfo`, and
finishes through `IOPMPowerSource::updateStatus()`.

It deliberately does **not** infer Snow `ExternalChargeCapable` from the
corroborating `SMBusHighCharge` bit, and it is not yet constructed by
ApplePMU.

See `docs/provenance/ApplePMU-snow-power-source-candidate.md`.

## Snow power-controller reconstruction

The historical `IOPMUPwrController` donor used the removed
`IOPwrController` API. Its candidate copy is now adapted to Snow as an
`IOService` using published Apple PowerPC power-management interfaces.

The candidate:

- asks the platform expert for `numBatteriesSupported()`, bounded to the two
  PMU battery selectors recovered from Apple source;
- initializes, attaches, starts and registers reconstructed
  `IOPMPowerSource` children using the lifecycle pattern published by Snow's
  AppleSmartBatteryManager;
- registers for `kPMUenvironmentInt` on interrupt-driven machines;
- reads `kPMUreadExtSwitches` and publishes `AppleExtSwitchBootState`;
- uses Apple's Snow PowerPC clamshell, AC, front-panel and battery event masks;
- maps AC transitions to the same root-domain
  `kIOPMSetACAdaptorConnected` semantics used by AppleSmartBattery;
- tears down the PMU client and attached power-source children explicitly.

For machines advertising `kPMEnvironEventsPolledMask`, the candidate does
not invent a timer cadence. It publishes
`ApplePMUEnvironmentPollingRequired = true` and keeps polling as an explicit
source boundary.

The controller is **not yet constructed by ApplePMU**, so this remains a
reviewable lifecycle reconstruction rather than an active provider path. See
`docs/provenance/ApplePMU-snow-power-controller-candidate.md`.

## Snow user-client compatibility

The candidate now accepts the ApplePMU user-client magic cookie
`0x0101BEEF` for root clients. This is not inferred from third-party code:
Apple's published Snow-compatible AppleCuda source explicitly accepts that PMU
cookie because Energy Saver passes it when controlling Auto-Restart.

The candidate mirrors the generic Snow compatibility behavior:

- legacy `AutoWake` -> `kIOPMUMessageLegacyAutoWake`;
- legacy `AutoPower` -> `kIOPMUMessageLegacyAutoPower`;
- `SleepNow` -> root-domain `kIOPMSleepNow`;
- `FileServer` -> PMU restart-on-power-loss state;
- publish the `FileServer` feature and register the root-domain
  `Automatic Restart On Power Loss` setting.

The FileServer hardware update uses the PMU `0x8F` power-up-event
read/modify/write protocol pinned in the later OpenPMU interface evidence,
changing only the AC-insert bit while preserving other event bits.

The private `AutoWakePriv` / `AutoPowerPriv` properties remain intentionally
unsupported in the candidate. Snow's normal scheduler writes distinct relative
`wake`/`poweron` seconds to IOPMrootDomain. The root-domain `wake` path is
now reconstructed by reading the current PMU RTC, adding Snow's relative
seconds with overflow protection, and programming the absolute four-byte
`0x80` wake timer; zero disables it with `0x82`. AppleCuda establishes that
scheduled power-on is a distinct controller operation, so `poweron` remains
unregistered until the PMU startup-timer wire mapping is recovered.


## Source authority

Apple source defines the base implementation and required client ABI. The
canonical contract map is
`docs/provenance/ApplePMU-snow-client-contract.md`.

OpenDarwin/XPostFacto is pinned only as later interface/behavior evidence.
Linux and FreeBSD PowerMac PMU implementations are pinned only as independent
corroboration for the undocumented public-source gap around the `0x7D`
speed packet and PMU interrupt bracket. Exact commits and blobs are recorded in
`SOURCE.json`.

## Remaining before active-source promotion

Promotion into `src/powerpc/` still requires source-level compatibility review
against Snow's complete IOKit/PowerPC build environment, an explicit build
target/personality, and then compile/link validation on the later PowerPC
toolchain. The generic Snow ApplePMU user-client compatibility surface is now represented.
Remaining source closure is provider-side construction/wiring of the
reconstructed `IOPMUPwrController`, the environment polling cadence required
by `kPMEnvironEventsPolledMask` platforms, the distinct PMU
scheduled-power-on/startup-timer mapping, explicit non-active build
target/personality integration, and then compile/link validation on the later
PowerPC toolchain.

Actual PMU interrupt routing, sleep/wake, processor-speed transitions, RTC,
power-source publication, external PMU-backed ADB, I2C, PC Card eject, and
machine-specific device-tree behavior remain PowerPC hardware validation work
once systems are attached to the homelab. NVRAM is no longer treated as an
ApplePMU provider child in this reconstruction.
