# AppleGPIO-131.0.0: promote the dependency-closed PowerPC targets

## Source identity and project delta

The immutable donor remains Apple tag `AppleGPIO-131.0.0`, upstream commit
`fb16319de8da7619f9e3d88a58453684d4328233`, tree
`4dbf8e63de70cde797f8af861491dfc80077ff47` with 14 blobs.

The active project is `src/powerpc/AppleGPIO-131.0.0/`, tree
`b2eb2427d3ba01dcef0c34565b1b689eaa143c68`.

All C/C++/header blobs remain byte-identical to the donor. The only changed blob
is `AppleGPIO.pbproj/project.pbxproj`.

## Target-specific acceptance

This project contains four KEXT targets. All four now have dependency closure in
the active Snow Leopard source tree and are accepted as working source:

- `com.apple.driver.AppleGPIO`;
- `com.apple.driver.MacIOGPIO`;
- `com.apple.driver.I2CGPIO`;
- `com.apple.driver.IOI2CDriveBayGPIO`.

Each already carried `OTHER_CFLAGS = "-D_BIG_ENDIAN"`; the working project
adds `VALID_ARCHS = ppc` to all four target build settings.

The exact four-line project delta is recorded in
`patches/AppleGPIO-131.0.0-core-ppc.patch`.

## AppleGPIO / IOPlatformFunction closure

The active MacRISC2 IOPlatformFunction source supplies the function object and
iterator methods used by AppleGPIO, including `getCommandFlags`,
`getCommandPHandle`, `getCommandIterator` and `getNextCommand`.
Its driver publishes the `InstantiatePlatformFunctions` operation used by
AppleGPIO to instantiate device-tree `platform-do-*` functions.

For on-demand and interrupt-generating functions, AppleGPIO calls
`publishPlatformFunction(this)`; the active IOPlatformFunction implementation
publishes the resulting function symbol as an IOService resource.

## MacIOGPIO / KeyLargo closure

MacIOGPIO calls the platform functions:

- `keyLargo_safeWriteRegUInt8`;
- `keyLargo_safeReadRegUInt8`;
- `mac-io-publishChild`.

The active AppleKeyLargo/K2 source creates and handles those exact platform
function names.

## I2CGPIO and DriveBay closure

I2CGPIO waits for `PPCI2CInterface.<node-name>` and drives I²C through
`callPlatformFunction`. The active AppleI2C PPCI2CInterface implements the
open/close/read/write/combined/standard-submode operations used by I2CGPIO.
The active IOI2CFamily source provides `IOI2CService` and `IOI2CDevice`,
including the read/write, lock/unlock and teardown surfaces used by the DriveBay
classes.

The earlier DriveBay boundary was too broad. In the published Apple
`IOI2CDriveBayMGPIO.cpp`, the block that waits for `ApplePMU` and calls
`registerForPMUInterrupts` is disabled inside a source comment. The active path
instead reads the device-tree `platform-drivebay-sense` property, derives the
`platform-drivebay-sense-<phandle>` resource, waits for that resource, and
uses the standard IOPlatformFunction interrupt register/enable/disable/
unregister selectors. That provider mechanism is represented by the accepted
IOPlatformFunction/AppleGPIO source already in the working tree.

ApplePMU is therefore not an active source dependency of
`com.apple.driver.IOI2CDriveBayGPIO`. The disabled fallback remains
donor-identical historical code; no implementation change is introduced.

## Acceptance boundary

This is source/API/build-policy acceptance. It establishes the source and
provider interfaces needed by all four AppleGPIO targets and makes each target
explicitly PPC-valid.

It does not establish that a particular PowerPC machine's device tree contains
the required `platform-drivebay-sense` function data, nor does it validate
interrupt routing, KEXT loading, GPIO register semantics, I²C electrical
behavior, sleep/wake restoration or client callback behavior. Those are later
compile/link/runtime/hardware validation steps on PowerPC systems.

No compilation or PowerPC hardware validation is claimed by this increment.
