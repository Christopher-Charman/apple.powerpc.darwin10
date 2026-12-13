# ApplePMU Snow adapter: non-active reconstruction candidate

## Status

A source-level ApplePMU reconstruction candidate is materialized at:

`historical/reconstructions/ApplePMU-snow-adapter/`

It is deliberately **not** under `src/powerpc/`, is not an accepted build
input, and does not change the acceptance state of any ApplePMU-dependent
target.

The candidate is derived from the pinned Apple Darwin 1.0/xnu-1.1 PMU donor.
All copied driver/controller files remain donor-identical except:

- `pmu.cpp`;
- `pmupriv.h`;
- `pmumisc.h`.

Exact evidence identities and candidate blobs are recorded in the candidate
`SOURCE.json`.

## Recovered later provider ABI

The candidate implements the provider surface already established from Apple's
published Leopard/Snow clients:

- service identity `ApplePMU` from the historical class;
- later published resource `IOPMU`;
- `sendMiscCommand`;
- `registerForPMUInterrupts`;
- `deRegisterClient`;
- `sleepNow`;
- `setSpeedNow`;
- `cpuReset`;
- `prepareForSleep`;
- `recoverFromSleep`.

Unknown platform functions continue through
`IOService::callPlatformFunction`.

## Later provider component layout

The historical Darwin 1.0 source topology is not used unchanged. Apple's later
XNU file list keeps `IOPMUADBController.cpp` open as a separate component,
explicitly disables `IOPMUNVRAMController.cpp`, and places RTC, power
controller and `IOPMPowerSource` on the closed ApplePMU provider side.

The candidate consequently no longer constructs internal ADB or NVRAM
children. The published later PMU-backed ADB controller remains the external
consumer of `ApplePMU`, and Snow's independent NVRAM stack remains
authoritative. RTC stays provider-side. The provider-side
`IOPMUPwrController` and `IOPMUPowerSource` lifecycle is now represented
inside this non-active reconstruction using Snow's own power-source/service
APIs; see `ApplePMU-snow-power-controller-candidate.md`.

The Apple source personality is also pinned directly:
`IOClass = ApplePMU`, `IOProviderClass = AppleVIADevice`,
`IONameMatch = pmu`. See
`docs/provenance/ApplePMU-later-provider-layout.md`.

## PMU interrupt adaptation

The historical Apple driver receives unsolicited PMU packets with the interrupt
mask in byte zero. Published later clients prove that the later provider removes
that byte from the payload and supplies it separately as the callback mask:

- AppleI2C's callback treats `buffer[0]` as PMU-I2C type information while the
  interrupt mask is a separate argument;
- ApplePMUPCCardEject treats `buffer[0]` as eject operation and
  `buffer[1]` as socket;
- IOPMUADBController treats the callback buffer as ADB/environment payload.

The candidate therefore dispatches:

`interrupt mask = interruptState[0]`

`payload length = charCountR - 1`

`payload = &interruptState[1]`

The original xnu-1.1 ADB/RTC/power internal consumers continue to see the
historical full packet. Later clients use a separate lock-protected client list;
callbacks are made outside the registration lock and snapshotted client objects
are retained for the duration of callback dispatch.

The provider also closes the hardware-enable side of the later registration
ABI. Apple's historical baseline
`kPMUMD2Int | kPMUbrightnessInt | kPMUADBint | kPMUoneSecInt` is preserved,
all currently registered later-client masks are ORed into it, and the resulting
byte is programmed through the historical `kPMUSetModem1SecInt` command after
registration or deregistration. This covers AppleI2C's published `0x01`,
PC Card's `0x04`, and ADB/environment masks without speculatively enabling
unregistered PMU interrupt classes.

## Sleep and reset commands

`sleepNow` reuses Apple's historical `kPMUsleepReq == 0x7F` transport with
the four-byte `MATT` signature and waits for `kPMUsleepAck == 0x70`. That
matches both Apple's historical command definitions/table and the pinned later
OpenPMU interface evidence.

`cpuReset` reuses Apple's historical `kPMUresetCPU == 0xD0` command. This is
the same command used by the Apple xnu-1.1 platform-expert restart hook. The
later MacRISC2 recovery caller invokes `cpuReset` and then deliberately spins
waiting for hardware reset.

## Processor-speed transition

Apple's MacRISC2 caller explicitly defines:

- level `0` = fast/high;
- level `1` = slow/low.

It stores that level, notifies the root domain, and during CPU quiesce invokes
`setSpeedNow(level)` before the existing low-level `ml_ppc_sleep()`
transition.

The public Apple provider source gap does not expose the later speed command.
Two independent PowerMac PMU implementations were therefore pinned as
**corroborating evidence only**:

- Linux commit `09a36f3815fa2b8b490d085bd52abe1817fe9b25`;
- FreeBSD mirror commit
  `29ea1ed6eb4abf9a89c0cff40da649fe4cefb240`.

Both implement the PMU speed transaction as command `0x7D` with payload
`WOOF` plus the low-speed selector. Both separate the PMU command from the
platform sleep/reset transition. FreeBSD additionally brackets the transition
by disabling/restoring the PMU CB1 unsolicited interrupt.

The candidate consequently implements only the PMU transaction:

`0x7D + 'W' 'O' 'O' 'F' + {0|1}`

and leaves the low-level CPU/platform transition in Apple's MacRISC/XNU path.

## prepareForSleep / recoverFromSleep

Snow XNU brackets the PPC processor-speed-change kernel sleep with
`ApplePMU.prepareForSleep` and `ApplePMU.recoverFromSleep`.

The historical Apple transport has separate VIA interrupt paths for unsolicited
PMU CB1 service and shift-register command completion. The candidate maps the
later bracket to:

- `prepareForSleep`: disable unsolicited PMU CB1 delivery;
- `recoverFromSleep`: restore unsolicited PMU CB1 delivery.

This leaves the shift-register command path available for the intervening
`setSpeedNow` transaction and matches the independently observed PowerMac PMU
lifecycle.

## Remaining source closure

This candidate does not yet establish active-source promotion. Before that:

1. the candidate must pass all source/provenance regressions;
2. its Snow IOKit/PowerPC compile surface must be reconciled in an explicit
   non-active build target/personality;
4. the generic Snow user-client compatibility surface is now reconstructed
   from Apple's published AppleCuda behavior: PMU cookie, root privilege,
   legacy AutoWake/AutoPower redirects, SleepNow and FileServer restart mode;
5. the root-domain AutoWakeSeconds path is now reconstructed as Snow-relative
   seconds converted through the current PMU RTC into the absolute 0x80 wake
   timer, with 0x82 disabling the timer. AppleCuda proves scheduled power-on is
   a distinct controller operation, so AutoPowerSeconds remains unresolved
   rather than being mapped onto the wake timer;
6. build/link must be verified on the appropriate PowerPC toolchain;
7. PMU transport, interrupt delivery, RTC/NVRAM/ADB/I2C, sleep/wake,
   scheduling and processor-speed behavior must be verified on PowerPC
   hardware.

AppleCuda's published Snow source supplies official Apple evidence for both
the legacy AutoWake/AutoPower compatibility behavior and the semantic split
between wake and power-on controller operations. The provider-side power-source/controller lifecycle is now bounded in source.
The next PMU-specific source-recovery boundary is the distinct scheduled
power-on/startup-timer wire mapping, followed by explicit non-active build
integration.

See also `docs/provenance/ApplePMU-snow-userclient-compat-candidate.md`.

No compilation or PowerPC hardware result is claimed by this increment.
