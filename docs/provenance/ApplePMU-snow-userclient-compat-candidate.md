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

## Scheduled wake reconstruction

Snow's normal scheduler writes `kIOPMSettingAutoWakeSecondsKey` as seconds
relative to current time. Apple's historical PMU source exposes the PMU RTC as
a four-byte big-endian clock value, while the pinned later OpenPMU interface
programs `kPMUtimerSet == 0x80` with a four-byte absolute 1904-epoch wake
time and uses `kPMUtimerDisable == 0x82` to clear it.

The candidate therefore registers **AutoWakeSeconds only**. For a non-zero
relative interval it reads the current PMU RTC, checks 32-bit addition for
overflow, forms the absolute wake time, encodes it explicitly as four
big-endian bytes, and sends command `0x80`. A zero interval sends `0x82`.

Apple's Snow `AppleCuda-110.0.2` source independently establishes that
scheduled wake and scheduled power-on are different controller operations:
`AutoWakePriv` reaches `setWakeTime`, while `AutoPowerPriv` reaches the
distinct `setPowerOnTime`. The candidate therefore does **not** register
`kIOPMSettingAutoPowerSecondsKey` and does not reuse the PMU wake timer for
scheduled power-on.

## Deliberately unresolved timer endpoints

The candidate still does **not** implement:

- private `AutoWakePriv` direct legacy-user-client programming;
- private `AutoPowerPriv` direct PMU power-on programming;
- root-domain `AutoPowerSeconds` hardware callback;
- WakeOnRing.

This is an intentional source-accuracy boundary. Scheduled wake is now
reconstructed; scheduled power-on remains unresolved until the distinct PMU
startup-timer wire mapping is recovered rather than inferred.

## Acceptance boundary

This increment is user-client/API reconstruction only. The provider remains
outside `src/powerpc/`; no build target/personality is added; no compile,
link, KEXT-load, PMU timer, shutdown/restart, sleep/wake, or hardware behavior
is claimed.
