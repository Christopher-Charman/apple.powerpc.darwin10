# ApplePMU Snow Leopard client contract

## Purpose

This record defines the ApplePMU provider surface that the canonical PowerPC
Snow Leopard source tree actually consumes. It separates three things that were
previously conflated:

1. Apple's historical, source-complete PMU transport implementation;
2. the later Leopard/Snow client ABI visible in published Apple consumers; and
3. targets that remain deliberately excluded until a compatible provider is
   reconstructed.

This is a source/ABI map. It does not promote an ApplePMU provider and does not
claim compilation, linking, KEXT loading, sleep/wake, CPU-speed changes or PMU
hardware operation.

## Provider identity required by published Snow/Leopard consumers

The later clients use both of these identities:

- service class/name match: `ApplePMU`;
- published resource: `IOPMU`.

The historical xnu-1.1 Apple provider is already class `ApplePMU`, but it
publishes `kPMUname == "PMU Driver"` rather than `IOPMU`. Any reconstruction
therefore has an explicit resource-compatibility delta even before platform
functions are considered.

## Platform-function ABI

Published Apple consumers establish this provider surface:

| Function | Observed caller | Contract evidence |
| --- | --- | --- |
| `sendMiscCommand` | IOI2CControllerPMU, AppleI2C/PPCI2CInterface, IOGraphics, ApplePMUPCCardEject, IOPMUADBController | single parameter-block argument containing command, send length/buffer and reply length/buffer |
| `registerForPMUInterrupts` | AppleI2C/PPCI2CInterface, ApplePMUPCCardEject, IOPMUADBController | interrupt mask, callback, caller |
| `deRegisterClient` | ApplePMUPCCardEject, IOPMUADBController | caller, interrupt mask |
| `sleepNow` | MacRISC2CPU, MacRISC4CPU | synchronous PMU sleep transition request |
| `setSpeedNow` | MacRISC2CPU, MacRISC4CPU | requested processor-speed selector in parameter 1 |
| `cpuReset` | MacRISC2CPU | no parameters; used by AGP recovery |
| `prepareForSleep` | Snow XNU IOPMrootDomain PPC speed-change path | no parameters |
| `recoverFromSleep` | Snow XNU IOPMrootDomain PPC speed-change path | no parameters |

The `sendMiscCommand` parameter block is structurally consistent across the
published Apple consumers and the pinned OpenDarwin/XPostFacto reconstruction:

```text
int command
IOByteCount sLength
UInt8 *sBuffer
IOByteCount *rLength
UInt8 *rBuffer
```

The later interrupt callback shape recovered from the pinned OpenPMU interface,
and matched by AppleI2C/IOADB client handlers, is:

```text
void callback(IOService *client,
              UInt8 matchingMask,
              UInt32 length,
              UInt8 *buffer)
```

OpenPMU is interface/behavior evidence only. The ABI above is accepted because
the Apple client source consumes it; OpenPMU is not treated as Snow source
authority.

## Active and retained consumers

### Active accepted/working-source consumers

- `IOI2CFamily-111.0.2/IOI2CControllerPMU` is a real source-phase target and
  calls `sendMiscCommand` after matching `ApplePMU`.
- `AppleI2C-400.0.3/PPCI2CInterface` calls `sendMiscCommand` and registers
  one PMU interrupt callback for its I²C client fan-out.
- `IOGraphics-392.1/IOFramebuffer` uses `sendMiscCommand` command `0xDC`
  to read the PPC clamshell/external-switch state.
- `AppleMacRISC4PE-204.0.9/MacRISC4CPU` acquires the `IOPMU` resource and
  calls `sleepNow` and `setSpeedNow`.
- `AppleMacRISC4PE-204.0.9/U3` also resolves the `IOPMU` resource as part of
  its sleep preparation state.
- `AppleMacRISC2PE-187.0.5/MacRISC2CPU` is accepted source/build-policy
  working source; it dynamically matches `ApplePMU` and calls `sleepNow`,
  `setSpeedNow` and `cpuReset` through `IOService::callPlatformFunction`.
- `IOPCCardFamily-48/ApplePMUPCCardEject` is accepted PPC32
  source/API/build-policy working source. It consumes `sendMiscCommand`,
  `registerForPMUInterrupts` and `deRegisterClient` through the contract
  recorded here; ApplePMU attachment, interrupt delivery and physical ejection
  remain runtime/native validation boundaries.
- Snow `xnu-1504.15.3` calls `prepareForSleep` and `recoverFromSleep`
  around the PPC `kIOPMProcessorSpeedChange` kernel sleep transition.
- active `PowerManagement-211.14/pmconfigd` restores the PPC listener for
  `ApplePMU` general-interest messages
  `kIOPMUMessageLegacyAutoWake` and
  `kIOPMUMessageLegacyAutoPower`.

These consumers mean ApplePMU is not merely an ADB/PC Card optional dependency:
it sits on canonical PowerPC I²C, graphics and platform power-management paths.

- `IOADBFamily-6/IOPMUADBController` is now accepted PPC32
  source/API/build-policy working source. Its donor source/header and original
  `AppleMacIODevice`/`adb` personality are active, and it dynamically
  consumes `sendMiscCommand`, `registerForPMUInterrupts`, and
  `deRegisterClient`. ApplePMU matching, interrupt delivery and ADB traffic
  remain provider/native/runtime validation boundaries.

### Not an active ApplePMU dependency

`AppleGPIO-131.0.0/IOI2CDriveBayMGPIO` retains an ApplePMU fallback only inside
a source comment. Its compiled path uses the
`platform-drivebay-sense-<phandle>` IOPlatformFunction resource and is accepted
independently of ApplePMU.

## What Apple's historical source already provides

The pinned Apple xnu-1.1 driver is not a blank starting point. It contains:

- the `ApplePMU : IOService` provider;
- VIA-backed PMU transport, workloop/command queue and interrupt servicing;
- direct `sendMiscCommand`;
- ADB, NVRAM and RTC child-controller source;
- `PE_read_write_time_of_day`, `PE_halt_restart`, `PE_poll_input` and
  `PE_write_IIC` hooks;
- `IORTC` publication;
- PMU command definitions including power-off `0x7E`, sleep request `0x7F`
  with the four-byte `MATT` signature, PC Card eject `0x4C`, CPU reset
  `0xD0`, and external-switch read `0xDC`.

The reconstruction problem is therefore primarily a **later ABI and lifecycle
adaptation over an Apple-origin transport**, not a new PMU protocol
implementation.

## Provider-promotion gate after source closure

The later public Apple source graph does not expose a source-complete
Leopard/Snow ApplePMU provider, so the isolated reconstruction remains outside
`src/powerpc/`. The original client-contract checklist is now source-closed
and regression-guarded:

- `IOPMU` resource publication;
- the later `callPlatformFunction` dispatcher;
- multi-client PMU interrupt registration/removal and callback fan-out;
- `sleepNow` lifecycle/interrupt sequencing;
- the recovered PowerMac `setSpeedNow` PMU command semantics;
- `cpuReset` mapping;
- `prepareForSleep` / `recoverFromSleep` semantics used by Snow XNU;
- legacy AutoWake/AutoPower service-message behavior and the distinct recovered
  wake/startup timer hardware paths;
- Snow AppleCuda-compatible FileServer, SleepNow and explicit unsupported
  `WakeOnRing` user-client behavior;
- compatibility of the historical transport with Snow IOKit/workloop,
  power-source, root-domain and interrupt APIs;
- external later consumers for I²C, platform CPU, PC Card eject and PMU-backed
  ADB without recreating obsolete internal ADB/NVRAM children.

The remaining provider-promotion gate is native Darwin 10 PowerPC compile/link
qualification of the isolated target, followed by explicit active-source
promotion and runtime/hardware validation. No unresolved source semantic is to
be filled by assumption. Apple source remains the implementation authority;
published Snow/Leopard Apple consumers define the required ABI; pinned OpenPMU
material is used only where it supplies explicit reconstruction evidence.


## Immutable donor metadata boundary — 18 December 2026

The historical donor directory `historical/donors/ApplePMU-xnu-1.1/` is an
immutable evidence object. Its `SOURCE.json` describes the donor/reconstruction
evidence and the consumer state at the point that donor record was pinned; it
must not be edited to track later working-source acceptance.

Current consumer classification is owned by this canonical Snow client-contract
record and the relevant component provenance. Accordingly, the donor tree is
restored byte-for-byte to
`19da2fa23ccb48aa0e00ecbf561e42eeda7fe1ef`. Later MacRISC2 and
ApplePMUPCCardEject acceptance remains recorded here and in their own provenance
documents without mutating the historical donor.
