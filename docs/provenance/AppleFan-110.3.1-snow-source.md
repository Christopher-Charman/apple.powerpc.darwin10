# AppleFan-110.3.1: PowerPC fan-control working source

## Source identity and working-tree delta

The immutable donor remains Apple tag `AppleFan-110.3.1`, upstream commit
`ea2710edf4c5f53bb98a9f4022982a5d2f9f299e`, tree
`012bd9b905b0540b8f79552166cb8ec69ae37b59`.

The active working source is `src/powerpc/AppleFan-110.3.1/`, tree
`0f4490f2c6edae86aae78c42056f25a029e1fbf4`.

All C++ and header blobs are byte-identical to the immutable donor. The only
changed blob is `AppleFan.pbproj/project.pbxproj`.

## PowerPC build-policy correction

The donor project contains five KEXT targets. `AppleFan`, `IOI2CADT746x`,
`AppleADM103x`, and `AppleADT746x` already set `VALID_ARCHS = ppc`.
`AppleK2Fan` is the sole target without an architecture constraint even
though it is a K2 PowerPC machine driver in the same project.

The PowerPC working tree adds only:

```
VALID_ARCHS = ppc;
```

to the `AppleK2Fan` target. The exact donor-to-working delta is retained in
`patches/AppleFan-110.3.1-ppc-k2fan-arch.patch`.

## Active dependency closure

The fan drivers consume two I2C surfaces now represented in the active Snow
working tree:

- `AppleFan`, `AppleADM103x`, and `AppleADT746x` use `PPCI2CInterface` from
  `AppleI2C-400.0.3`, including `openI2CBus`, `readI2CBus`, `writeI2CBus`,
  and `closeI2CBus`.
- `IOI2CADT746x` subclasses `IOI2CDevice` from active
  `IOI2CFamily-111.0.2`.
- `AppleFan` locates the `PPCI2CInterface.i2c-uni-n` resource; the active
  AppleI2C interface retains that resource contract.
- `AppleK2Fan` uses the `IOPlatformPlugin` resource through IOService and the
  same IOService power-management callbacks retained by Snow XNU.

## Snow Leopard KPI review

The active Snow XNU `IOService` surface retains `waitForService`,
`resourceMatching`, `serviceMatching`, `registerPowerDriver`, and
`setPowerState`, all used by the donor implementation. The active I2C sources
retain the specific interfaces consumed by the donor.

No source-level API removal was found that requires reverting a later Snow
component or changing the AppleFan implementation.

## Acceptance boundary

This promotion establishes editable PowerPC working source, closes the source
dependencies used by the implementation, and removes the host/default
architecture ambiguity from the AppleK2Fan target. It does not validate fan
tachometry, thermal calibration, machine-specific device-tree matching,
platform-plugin behavior, sleep/wake fan restoration, or physical I2C
transactions.

No compilation, KEXT loading, fan/thermal control, I2C transaction, or hardware
validation is performed on PowerPC-Darwin.org.
