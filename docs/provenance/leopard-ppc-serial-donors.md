# Leopard PowerPC SCC and RS-232 serial donor layer

This layer recovers two exact Mac OS X 10.5.8 serial-driver source trees as immutable PowerPC donors:

| Project | Apple tag | Commit | Exact tree | Blobs |
| --- | --- | --- | --- | ---: |
| AppleRS232Serial | `AppleRS232Serial-130.2.7` | `591caa0bb7dc4b3e1752b72afbea27254c7474e1` | `b0d39eefbc7332f0ab42d69f692290f6b1971bbd` | 16 |
| AppleSCCSerial | `AppleSCCSerial-132.4.2` | `fbf8664a4eea907c391f5178726d3967909513b8` | `44bcfc7a47cbbdfcf545fa1279ca5bc9a20f795d` | 23 |

Both imported repository subtrees match the listed Apple Git trees exactly, including historical binary/project artifacts preserved through raw Git blobs.

## PowerPC serial role

Both drivers are IOSerialFamily plug-ins and use the PowerPC MacIO/DBDMA path.

`AppleRS232Serial` subclasses `IOSerialDriverSync`, consumes `AppleMacIODevice`, includes `<IOKit/ppc/IODBDMA.h>` and allocates DBDMA command descriptors for serial transfers. Its power path uses platform functions such as modem power/reset operations.

`AppleSCCSerial` likewise subclasses `IOSerialDriverSync`, consumes `AppleMacIODevice`, includes PowerPC DBDMA support, implements SCC register/interrupt handling and exposes an `IORS232SerialStreamSync` nub. Its source explicitly identifies the implementation as Mac OS X IOKit PPC code.

These drivers are grouped as one serial hardware layer because they both depend on the same IOSerialFamily/MacIO/DBDMA contracts while serving SCC/RS-232 modem and serial hardware.

## Scope boundary

These are immutable Leopard donor sources under `src/releases/10.5.8/`. Promotion requires Snow Leopard IOSerialFamily/AppleMacIO/DBDMA, matching and power-management review.

No compilation, serial-port activation, modem power/reset, DMA programming, KEXT loading or hardware validation is performed on PowerPC-Darwin.org.
