# AppleThermal-101.3.2: promote the PowerPC thermal working source

## Source identity and working-tree delta

The immutable donor remains Apple tag `AppleThermal-101.3.2`, upstream commit
`6b1e76608d130a1a9da3e6f500e1f6f35148195f`, tree
`0b6f780f2600ac0fc1048964bc049b27bb5eeb99` with four blobs.

The active working source is `src/powerpc/AppleThermal-101.3.2/`, tree
`02a1b90074b66735e3e5931ac0a0c06c485f8a16`.

All C++/header blobs are byte-identical to the donor. The only changed blob is
`AppleThermal.xcodeproj/project.pbxproj`.

## PowerPC build-policy correction

The upstream Xcode target did not constrain architecture in Development,
Deployment or Default. The PowerPC working tree adds to each target
configuration:

```
ARCHS = ppc;
VALID_ARCHS = ppc;
```

The implementation source remains unchanged. The exact donor-to-working delta
is retained in `patches/AppleThermal-101.3.2-ppc-arch.patch`.

## Active dependency closure

AppleThermal attaches to an `AppleMacIODevice` named `power-mgt`, reads its
device-tree thermal information and waits for the resource
`PPCI2CInterface.i2c-uni-n`.

The active `AppleI2C-400.0.3` source provides `PPCI2CInterface` and retains
all methods AppleThermal invokes:

- `openI2CBus`;
- `setStandardMode`;
- `setPollingMode`;
- `writeI2CBus`;
- `readI2CBus`;
- `closeI2CBus`.

The interface header itself documents `PPCI2CInterface.i2c-uni-n` as the
Uni-N I²C resource name.

## Snow Leopard KPI review

Snow XNU retains:

- `AppleMacIODevice`;
- `IODTMatchNubWithKeys`;
- IOService `waitForService` and `resourceMatching`;
- `joinPMtree`, `registerPowerDriver` and the
  `setPowerState(unsigned long, IOService *)` callback.

The driver is therefore source-compatible with the active platform/I²C/PM
interfaces required by its existing implementation.

## Acceptance boundary

This promotion establishes editable PPC working source and source-level API
compatibility. It does not validate the thermostat register programming,
machine-specific `thermal-info` payloads, sensor calibration, fan interaction,
sleep/wake restoration or I²C electrical behavior.

No compilation, KEXT loading, I²C transaction, thermostat programming or
hardware validation is performed on PowerPC-Darwin.org.
