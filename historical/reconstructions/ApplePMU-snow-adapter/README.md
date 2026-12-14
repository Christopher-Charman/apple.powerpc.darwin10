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
donor-identical except `pmu.cpp`, `pmupriv.h`, `pmumisc.h`, and the reconstructed `IOPMUPwrController.cpp/.h` pair.
`ApplePMUUserClient.cpp/.h` are reconstruction files derived from the
compatibility behavior Apple publishes in Snow's `AppleCuda-110.0.2`.

## Implemented candidate delta

The candidate now supplies the mapped later service contract:

- publishes `IOPMU` while retaining the historical `PMU Driver` resource;
- bridges the published `sendMiscCommand` parameter block to Apple's original
  synchronous PMU transport;
- supports multi-client `registerForPMUInterrupts` /
  `deRegisterClient` and reprograms the PMU hardware interrupt-enable byte as
  Apple's historical baseline OR the union of registered later-client masks;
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
mask/payload dispatcher, while RTC remains provider-side. The later
`IOPMUPwrController` lifecycle is now reconstructed as a non-active
provider-side child and wires the bounded ApplePMUPowerSource objects described
below.

## Snow power-source reconstruction

The later closed provider also contains an IOPMUPowerSource.cpp/.h component.
The bounded non-active reconstruction retains those component filenames but
defines ApplePMUPowerSource as a distinct subclass of Snow's IOPMPowerSource;
this avoids the C++ self-inheritance collision exposed during compile-surface
review.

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
corroborating `SMBusHighCharge` bit. The reconstructed
`IOPMUPwrController` now creates at most the two Apple-published PMU battery
selectors, attaches/starts/registers them using Snow's own IOService battery
lifecycle, publishes the initial external-switch state, and translates
lid/AC/front-panel/battery events through Snow's root-domain power
notifications. Battery reads are deliberately deferred to a separate
controller workloop: the PMU interrupt callback runs on ApplePMU's transport
workloop, while `IOPMPowerSource::updateStatus()` synchronously sends PMU
commands. Lid transitions use Snow's clamshell notifications, front-panel
presses use `kIOPMPowerButton`, and exhausted installed sources are reported
as `kIOPMPowerEmergency` only after the deferred refresh. OpenPMU is used only for the closed
controller behavior; Snow XNU and Snow PowerManagement remain API/lifecycle
authority.

See `docs/provenance/ApplePMU-snow-power-source-candidate.md` and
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

Snow's normal scheduler writes distinct relative `wake`/`poweron`
seconds to IOPMrootDomain. The root-domain `wake` path reads the current PMU
RTC, adds Snow's relative seconds with overflow protection, and programs the
absolute four-byte `0x80` wake timer; zero disables it with `0x82`.

Scheduled power-on is independently reconstructed from Apple's NewWorld
`via-pmu-99` and `via-pmu-2000` Power Manager plugins. The `poweron`
path reads the same PMU RTC, adds the relative seconds, and programs PMU
`0x8E` selector `0x00` plus the four-byte absolute startup time; selector
`0x02` disables the startup timer. Private `AutoWakePriv` and
`AutoPowerPriv` now use those same distinct hardware paths, while the public
legacy properties remain queue redirects.


## Source authority

Apple source defines the base implementation and required client ABI. The
canonical contract map is
`docs/provenance/ApplePMU-snow-client-contract.md`.

Apple's NewWorld `via-pmu-99` and `via-pmu-2000` Power Manager plugin
binaries are pinned as implementation evidence for the distinct `0x8E`
startup-timer protocol; see
`docs/provenance/ApplePMU-newworld-startup-timer-evidence.md`.

OpenDarwin/XPostFacto is pinned only as later interface/behavior evidence.
Linux and FreeBSD PowerMac PMU implementations are pinned only as independent
corroboration for the undocumented public-source gap around the `0x7D`
speed packet and PMU interrupt bracket. Exact commits and blobs are recorded in
`SOURCE.json`.

## Remaining before active-source promotion

Promotion into `src/powerpc/` still requires source-level compatibility review
against Snow's complete IOKit/PowerPC build environment and compile/link
validation on the later PowerPC toolchain. The generic Snow ApplePMU
user-client compatibility surface and the later provider-side
`IOPMUPwrController` environment/power-source lifecycle are represented.

The candidate now also carries a **non-active** `ApplePMU.xcodeproj` and
`Info-ApplePMU.plist`. The target is ppc-only and contains exactly the later
provider-side sources: `pmu.cpp`, `ApplePMUUserClient.cpp`,
`IOPMURTCController.cpp`, `IOPMUPwrController.cpp`, and
`IOPMUPowerSource.cpp`. The retained historical ADB and NVRAM controller
files are deliberately absent from the build phase. Linker preflight retains
`com.apple.kernel.6.0` for the restored Snow PPC System6.0 compatibility
symbols and adds `com.apple.kpi.private = 8.0` for the controller's direct
`IOPlatformExpert` virtual-method use. IOADBFamily remains external and no
Unsupported KPI is added because the restored System6.0 PPC set already covers
the legacy `PE_write_IIC` hook. This is build metadata, not a build-success
claim.

The scheduled power-on/startup-timer source boundary is now closed by pinned
Apple NewWorld PMU plugin evidence. The build frontier is actual PowerPC
compile/link compatibility validation of the isolated target.

Actual PMU interrupt routing, sleep/wake, processor-speed transitions, RTC,
power-source publication, external PMU-backed ADB, I2C, PC Card eject, and
machine-specific device-tree behavior remain PowerPC hardware validation work
once systems are attached to the homelab. NVRAM is no longer treated as an
ApplePMU provider child in this reconstruction.
