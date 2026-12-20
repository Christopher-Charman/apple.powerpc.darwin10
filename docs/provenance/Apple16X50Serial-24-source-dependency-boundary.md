# Apple16X50Serial-24 source dependency boundary

## Objective

Close the source-facing dependency boundary for the already accepted Snow Leopard PowerPC core `Apple16X50Serial` target without reintroducing its separately scoped ACPI plug-in and without changing driver implementation source.

## Core target boundary

The accepted PowerPC project keeps `Apple16X50Serial` as an independent native target. Its target dependency list is empty after the earlier core/ACPI separation, while the distinct `Apple16X50ACPI` and embedded targets remain present for platforms that intentionally select them.

The core KEXT personality matches `IOPCIDevice`. Its `OSBundleLibraries` contract requires:

- `com.apple.iokit.IOPCIFamily` version 2.5 or newer;
- `com.apple.iokit.IOSerialFamily` version 10.0.2 or newer;
- Darwin 10 KPI iokit/libkern/mach interfaces.

The canonical Snow providers satisfy those declared bundle floors:

- `IOPCIFamily-144` reports bundle version 2.6.5;
- `IOSerialFamily-56` reports bundle version 10.0.3;
- `xnu-1504.15.3` supplies the accepted Darwin 10 KPI/kernel source boundary.

## Consumed IOPCI interface

`Apple16X50PCI.cpp` and `Apple16X50PCI.h` consume the Snow `IOPCIDevice` contract for PCI identity, BAR/configuration access, mapped I/O and enable state. The accepted `IOPCIFamily-144/IOKit/pci/IOPCIDevice.h` supplies the methods used by the driver, including:

- `getDeviceNumber`, `getFunctionNumber`, `getBusNumber`;
- `configRead32`, `configWrite32`;
- `mapDeviceMemoryWithRegister`;
- `ioRead8`, `ioWrite8`;
- `setIOEnable`, `setMemoryEnable`, `setBusMasterEnable`.

No missing PCI source shim is identified.

## Consumed IOSerial interface

`Apple16X50UARTSync` subclasses `IORS232SerialStreamSync`, which is present in the accepted `IOSerialFamily-56` headers and derives from `IOSerialStreamSync`. The latter supplies the serial stream contract overridden by the driver, including acquire/release, state watching, event handling, and data enqueue/dequeue methods.

The IOSerialFamily Snow project already carries PowerPC in its desktop architecture set (`x86_64 i386 ppc`). No missing serial-family source shim is identified.

## DarwinBuild context

Apple's 10A432 DarwinBuild record identifies `Apple16X50Serial = 24` with header dependencies on `IOACPIFamily`, `IOPCIFamily`, `IOSerialFamily`, and `xnu`. That record describes the complete Apple project, including the ACPI target. The accepted PowerPC **core** target is intentionally narrower: the prior reviewed patch removed only its direct target dependency on `Apple16X50ACPI`; the ACPI target itself remains available and unchanged.

Accordingly, IOACPIFamily is not reclassified as a required core-provider dependency merely because the project-wide DarwinBuild record names it.

## Native qualification gate

`tools/native-apple16x50serial-24-ppc-build.sh` is the next bounded gate. On a Darwin 10 PowerPC host it builds only the `Apple16X50Serial` Deployment target as thin PPC, verifies the resulting KEXT executable with `file`, `lipo`, and checksum evidence, and records that no ACPI plug-in build or runtime operation was requested.

The gate is included in the aggregate native PowerPC qualification suite.

## Result

The Apple16X50Serial-24 **core source dependency graph** is closed against accepted Snow `IOPCIFamily-144`, `IOSerialFamily-56`, and `xnu-1504.15.3`. No additional driver source mutation is justified by this review.

Native compile/link, KEXT dependency resolution, KEXT load, PCI probing/configuration, serial I/O, power-management behavior, interrupt handling, sleep/wake and hardware validation remain separate later gates.
