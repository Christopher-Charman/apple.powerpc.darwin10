# AppleGPIO-131.0.0: promote the dependency-closed PowerPC targets

## Source identity and project delta

The immutable donor remains Apple tag `AppleGPIO-131.0.0`, upstream commit
`fb16319de8da7619f9e3d88a58453684d4328233`, tree
`4dbf8e63de70cde797f8af861491dfc80077ff47` with 14 blobs.

The active project is `src/powerpc/AppleGPIO-131.0.0/`, tree
`d0521926a837174b367ce32684124a1420174de0`.

All C/C++/header blobs remain byte-identical to the donor. The only changed blob
is `AppleGPIO.pbproj/project.pbxproj`.

## Target-specific acceptance

This project contains multiple KEXT targets and they are not treated as one
acceptance unit.

The following targets have dependency closure in the active Snow Leopard tree
and are accepted as working source:

- `com.apple.driver.AppleGPIO`;
- `com.apple.driver.MacIOGPIO`;
- `com.apple.driver.I2CGPIO`.

Each already carried `OTHER_CFLAGS = "-D_BIG_ENDIAN"`; the working project
adds `VALID_ARCHS = ppc` to those three target build settings.

`com.apple.driver.IOI2CDriveBayGPIO` remains present in the materialized
source but is **not accepted**. Its `IOI2CDriveBayMGPIO` path waits for and
registers interrupt callbacks with `ApplePMU`; ApplePMU is not currently an
accepted active working-source dependency. Historical ApplePMU implementation and
interface-reconstruction donors are now pinned separately, but that evidence does
not establish Snow compatibility. The target is deliberately left without the
new PPC-validity mutation until its provider dependency closure is reviewed.

The exact three-line project delta is recorded in
`patches/AppleGPIO-131.0.0-core-ppc.patch`.

## AppleGPIO / IOPlatformFunction closure

The active MacRISC2 IOPlatformFunction source supplies the function object and
iterator methods used by AppleGPIO, including `getCommandFlags`,
`getCommandPHandle`, `getCommandIterator` and `getNextCommand`.
Its driver publishes the `InstantiatePlatformFunctions` operation used by
AppleGPIO to instantiate device-tree platform-do-functions.

## MacIOGPIO / KeyLargo closure

MacIOGPIO calls the platform functions:

- `keyLargo_safeWriteRegUInt8`;
- `keyLargo_safeReadRegUInt8`;
- `mac-io-publishChild`.

The active AppleKeyLargo/K2 source creates and handles those exact platform
function names.

## I2CGPIO closure

I2CGPIO waits for `PPCI2CInterface.<node-name>` and drives IÂ²C through
`callPlatformFunction`. The active AppleI2C PPCI2CInterface implements the
open/close/read/write/combined/standard-submode callPlatformFunction operations
used by I2CGPIO. The active IOI2CFamily source contains the IOI2C service/device
classes used by the project's IÂ²C personalities.

Snow IOService retains the generic platform-function, service matching,
resource publication and power-management surfaces used by these targets.

## Acceptance boundary

Acceptance is target-specific. The active source tree is editable as a unit,
but this record does not accept the DriveBay KEXT, ApplePMU interactions,
device-tree platform-function data, interrupt routing, GPIO register semantics,
IÂ²C GPIO electrical behavior, sleep/wake restoration or client callback
correctness.

No compilation, KEXT loading, GPIO/IÂ²C access, interrupt registration or
hardware validation is performed on PowerPC-Darwin.org.
