# PowerPC NVRAM working sources: Core99 and flash implementations

## Source identities

Two Mac OS X 10.5.8 NVRAM controller projects are now materialized unchanged as
PowerPC working source:

| Project | Apple tag | Upstream commit | Donor/active tree | Blobs |
| --- | --- | --- | --- | ---: |
| AppleCore99NVRAM | `AppleCore99NVRAM-111.3.1` | `ca05d4d280817c2d097a4b24762076a57c601d8d` | `82c89cd715a3dbf3c841d06d9be4fa50f73bc1e4` | 3 |
| AppleFlashNVRAM | `AppleFlashNVRAM-105.4.0` | `47a637cbd7e13ae9129cfd9644cc4e06c293bd55` | `f702567c2520ae867df97e178dbbe544fc90bc7a` | 3 |

The active paths are:

- `src/powerpc/AppleCore99NVRAM-111.3.1/`;
- `src/powerpc/AppleFlashNVRAM-105.4.0/`.

Each active tree is byte/mode-identical to its immutable donor under
`src/releases/10.5.8/`. No source or project file is modified during
promotion.

## Snow Leopard NVRAM contract

Snow Leopard XNU 1504.15.3 retains `IONVRAMController` with the same controller
surface consumed by both projects:

```cpp
virtual bool start(IOService *provider);
virtual void sync(void);
virtual IOReturn read(IOByteCount offset, UInt8 *buffer, IOByteCount length) = 0;
virtual IOReturn write(IOByteCount offset, UInt8 *buffer, IOByteCount length) = 0;
```

The Snow implementation of `IONVRAMController::start` registers the controller
through `getPlatform()->registerNVRAMController(this)`, and
`IOPlatformExpert` retains that registration method.

Both projects use `provider->mapDeviceMemoryWithIndex(0)`; Snow
`IOService` retains that API and Snow `IOMemoryMap` retains the address
accessors used by the drivers.

## Hardware roles

`AppleCore99NVRAM` matches Open Firmware `nvram` / `flash` platform
devices and implements the Core99 dual-area generation/checksum/shadow scheme.

`AppleFlashNVRAM` provides the later flash implementation with concrete
Micron/Sharp and AMD subclasses and matching for their BootROM flash devices.

They are alternative platform implementations for the NVRAM hardware present on
different PowerPC machines, not two layers that must attach simultaneously to
the same provider.

## Existing architecture contracts

`AppleCore99NVRAM` explicitly sets `VALID_ARCHS = ppc` for its target and
Development/Deployment/Default target configurations.

The older AppleFlashNVRAM project format places `VALID_ARCHS = ppc` directly
on its KEXT target. Both KEXTs are `OSBundleRequired = Root`.

No architecture widening or source mutation is introduced.

## Acceptance boundary

This is source/API promotion, not flash or boot-variable validation. It does not
prove KEXT linkage, attachment priority between NVRAM implementations, correct
partition selection, checksum/generation behavior on a particular BootROM, or
safe flash erase/program operations.

No compilation, NVRAM read/write, boot-variable mutation, flash programming,
KEXT loading or hardware validation is performed on PowerPC-Darwin.org.
