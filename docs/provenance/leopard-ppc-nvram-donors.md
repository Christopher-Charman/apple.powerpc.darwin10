# Leopard PPC NVRAM donor layer

This layer recovers two exact Mac OS X 10.5.8 NVRAM controller sources as immutable donors:

| Project | Apple tag | Commit | Exact tree | Blobs |
| --- | --- | --- | --- | ---: |
| AppleCore99NVRAM | `AppleCore99NVRAM-111.3.1` | `ca05d4d280817c2d097a4b24762076a57c601d8d` | `82c89cd715a3dbf3c841d06d9be4fa50f73bc1e4` | 3 |
| AppleFlashNVRAM | `AppleFlashNVRAM-105.4.0` | `47a637cbd7e13ae9129cfd9644cc4e06c293bd55` | `f702567c2520ae867df97e178dbbe544fc90bc7a` | 3 |

Both imported repository subtrees match the listed Apple Git trees exactly.

## Boot/platform role

Both drivers subclass `IONVRAMController` and manage flash-backed NVRAM storage associated with the machine BootROM.

`Core99NVRAM` maps the NVRAM device region, maintains two alternating NVRAM areas with generation/checksum validation, shadows the active area in memory, and exposes read/write/sync operations through the NVRAM controller contract.

`AppleFlashNVRAM` provides the later abstract flash-NVRAM controller with Micron/Sharp and AMD concrete implementations. It likewise maps flash storage, selects the active NVRAM partition, maintains a shadow copy and implements read/write/sync dispatch.

These sources are therefore part of the PowerPC boot/platform state path and are grouped separately from optional peripheral drivers.

## Scope boundary

These are Leopard donor sources under `src/releases/10.5.8/`, not accepted Snow Leopard KEXTs. Promotion requires comparison against the 10.6.8 IONVRAMController/XNU/IOKit contract and the intended PowerPC platform matching before any working-tree copy is created.

No compilation, NVRAM read/write, boot-variable mutation, flash erase/programming, KEXT loading or hardware validation is performed on PowerPC-Darwin.org.
