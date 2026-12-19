# ApplePMU Snow user-client compatibility candidate

## Scope

The non-active ApplePMU reconstruction now contains a bounded user-client
compatibility layer at:

`historical/reconstructions/ApplePMU-snow-adapter/ApplePMUUserClient.cpp`

and

`historical/reconstructions/ApplePMU-snow-adapter/ApplePMUUserClient.h`.

This remains reconstruction source outside `src/powerpc/`; it does not make
ApplePMU an accepted build input.

## Apple Snow authority

Apple does not publish the later ApplePMU user-client source in the Snow release
graph. It does publish the compatibility behavior in `AppleCuda-110.0.2`.

That source explicitly:

- defines `kApplePMUUserClientMagicCookie = 0x0101BEEF`;
- accepts that cookie in `AppleCuda::newUserClient()`;
- documents that current Energy Saver passes the PMU cookie when changing
  Auto-Restart;
- requires root privilege;
- redirects legacy `AutoWake` to
  `kIOPMUMessageLegacyAutoWake`;
- redirects legacy `AutoPower` to
  `kIOPMUMessageLegacyAutoPower`;
- routes `SleepNow` through IOPMrootDomain;
- exposes `FileServer` for restart-after-power-loss;
- registers AutoWake, AutoPower and RestartOnPowerLoss with the root-domain PM
  settings controller.

The accepted AppleCuda source is Apple tag `AppleCuda-110.0.2`, commit
`9ffadd585758abb84d7b2a2c9d722a991d93d29c`, exact upstream tree
`33f69b500dece2e7421b669795249076f27b426a`.

## Snow scheduler path

Snow's `IOKitUser-514.16.50/pwr_mgt.subproj/IOPMAutoWake.c` establishes the
normal scheduler contract. For ApplePMU and AppleSMU it computes seconds
relative to current time and writes:

- `kIOPMSettingAutoWakeSecondsKey`;
- `kIOPMSettingAutoPowerSecondsKey`;

to IOPMrootDomain.

The public legacy user-client properties are therefore queue-compatibility
entry points, not the primary Snow hardware programming path.

## Implemented compatibility surface

The candidate provider now:

- accepts only the PMU cookie `0x0101BEEF`;
- requires root privilege;
- creates `ApplePMUUserClient`;
- maps `SleepNow` to root-domain `kIOPMSleepNow`;
- maps public `AutoWake` and `AutoPower` properties to the same legacy
  messages used by Snow AppleCuda;
- publishes the root-domain `FileServer` feature;
- registers `Automatic Restart On Power Loss` as a PM setting;
- implements FileServer mode as a PMU `0x8F` power-up-event
  read/modify/write, changing only `kPMUwakeUpOnACInsert`.

The PMU `0x8F` event subcommands and event bits are pinned from the later
OpenPMU interface evidence. Apple's own historical PMU command table already
marks `0x8F` as a variable-length command/response, and real ApplePMU
registry state exposes a `FileServer` property; the non-Apple source is used
only to recover the unpublished later wire-level mutation.

## User-client input safety

The compatibility user client validates the byte length of boolean `OSData`
properties before dereferencing them. Empty `FileServer` or `SleepNow`
payloads return `kIOReturnBadArgument` rather than reaching
`OSData::getBytesNoCopy()` with a zero-length object. Regression coverage
locks this boundary because Snow XNU returns no byte pointer for empty
`OSData`.

## Scheduled wake and power-on reconstruction

Snow's normal scheduler writes `kIOPMSettingAutoWakeSecondsKey` and
`kIOPMSettingAutoPowerSecondsKey` as seconds relative to current time.

The wake path remains the previously recovered PMU contract:

- read the current PMU RTC;
- add the relative interval with UInt32 overflow protection;
- encode the absolute 1904-epoch time as four explicit big-endian bytes;
- send PMU `0x80` to set wake;
- send PMU `0x82` when the interval is zero.

Scheduled power-on now has independent Apple implementation evidence. The
pinned NewWorld `via-pmu-99` and `via-pmu-2000` Power Manager plugins both
implement startup through PMU command `0x8E`:

- selector `0x00` plus four-byte absolute time sets startup;
- selector `0x01` reads startup;
- selector `0x02` disables startup.

The candidate consequently registers **both** root-domain settings. Its
`AutoPowerSeconds` callback reads the current PMU RTC, adds Snow's relative
seconds with the same overflow guard, and sends `0x8E` selector `0x00` with
the absolute big-endian time. A zero interval sends selector `0x02`.

This remains deliberately separate from the wake timer. The side-by-side Apple
NewWorld plugin implementations use `0x80/0x88/0x82` for wake and `0x8E`
selectors for startup.

See
`docs/provenance/ApplePMU-newworld-startup-timer-evidence.md`.

## Private compatibility endpoints

Apple's Snow `AppleCuda-110.0.2` source establishes the private legacy
payload contract as relative seconds:

- `AutoWakePriv` calls its wake-time setter;
- `AutoPowerPriv` calls `setPowerOnTime(newTime)`, which reads the current
  RTC and adds `newTime` before programming hardware.

The candidate now mirrors that compatibility surface. Malformed-length private
timer payloads are treated as zero, matching AppleCuda; the corresponding PMU
wake or startup timer is therefore disabled.

Public `AutoWake` and `AutoPower` remain message redirects into the modern
PowerManagement queue path rather than direct hardware writes.

Snow AppleCuda also supplies the authoritative legacy result for `WakeOnRing`.
Its user client recognizes an `OSData` `WakeOnRing` property, explicitly
documents Cuda modem-ring wake as unsupported, and returns
`kIOReturnUnsupported` instead of programming hardware. The ApplePMU
candidate now mirrors that typed compatibility branch. This closes the
user-client behavior without inventing a PMU modem-ring command, interrupt, or
hardware capability.

## Acceptance boundary

The PMU cookie, public legacy redirects, private timer endpoints, root-domain
wake/power-on settings, their distinct PMU wire mappings, and the explicit
unsupported `WakeOnRing` compatibility result are now represented at source
level.

The provider remains outside `src/powerpc/`; its Xcode target remains
non-active. No PowerPC compilation, linking, KEXT loading, scheduled-startup
hardware result, sleep/wake result or runtime acceptance is claimed by this
source increment.
