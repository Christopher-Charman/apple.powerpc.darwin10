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
`historical/donors/ApplePMU-xnu-1.1/`. All files remain donor-identical except
`pmu.cpp`, `pmupriv.h`, and `pmumisc.h`.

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
toolchain. The old ApplePMU user-client compatibility surface—especially
legacy `AutoWake` / `AutoPower` property redirection—is tracked separately;
AppleCuda supplies official Apple evidence for that compatibility behavior.

Actual PMU interrupt routing, sleep/wake, processor-speed transitions, RTC,
NVRAM, ADB, I2C, PC Card eject, and machine-specific device-tree behavior remain
PowerPC hardware validation work once systems are attached to the homelab.
