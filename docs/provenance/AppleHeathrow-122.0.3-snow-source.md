# AppleHeathrow-122.0.3: Snow Leopard PowerPC platform dependency

## Source identity and role

`AppleHeathrow-122.0.3` is Apple's last published AppleHeathrow source, tag `AppleHeathrow-122.0.3`, commit `0b31bd35d3e94029d7fc0d6fbf21ac1859c22e18`, exact Git tree `0e659c956a8461d098f0b1ae31e5e53757e458f7`.

The source is materialized unchanged at `src/powerpc/AppleHeathrow-122.0.3/`. It is a separately published historical PowerPC platform dependency, not a relabelled Mac OS X 10.5.8 or 10.6.8 release member.

The legacy project already sets `MODULE_NAME = com.apple.platform.AppleHeathrow`, `PRODUCT_NAME = AppleHeathrow`, and `VALID_ARCHS = ppc`. No source or build-setting mutation is introduced.

## Snow XNU compatibility

`Heathrow` subclasses `AppleMacIO`. Snow XNU retains the superclass and the interfaces consumed by the driver, including `start`, `processNub`, `publishBelow`, IOService interrupt registration/enablement, device-tree helpers, power-management initialization, and platform-expert registration.

The Heathrow interrupt controller derives directly from `IOInterruptController`. Its vector callbacks use `long` vector indices; Snow defines `IOInterruptVectorNumber` as `long` outside LP64, matching this PPC32 acceptance. The `IOInterruptVector` fields Heathrow accesses—registration, soft/hard disable state, active state, nub/source/target/handler/refCon—remain present.

Heathrow's private `initInterruptController(IOService *, IOLogicalAddress)` is called directly by the Heathrow driver. It does not override the later `IOSharedInterruptController` initializer. Snow retains `IOLogicalAddress` as an `IOVirtualAddress` typedef.

Snow XNU also retains the complete PowerPC DBDMA helper surface used by Heathrow, including channel registers, reset, command pointer and branch/interrupt/wait selector getters/setters.

## Platform-function dependency closure

The source registers and implements the exact legacy platform selectors required by the active AppleOnboardAudio legacy provider path:

- `heathrow_writeRegUInt8`;
- `heathrow_safeWriteRegUInt8`;
- `heathrow_safeReadRegUInt8`;
- `heathrow_safeWriteRegUInt32`;
- `heathrow_safeReadRegUInt32`.

`AppleOnboardAudio-258.3.1/AppleLegacyAudio/AudioHardwareMux.cpp` consumes the 8-bit read/write selectors, while `AudioHardwarePower.cpp` consumes the safe 32-bit write selector on Heathrow-era machines. This source therefore closes a concrete runtime provider edge needed before the Apple02Audio provider can be accepted.

## Acceptance boundary

This is source/API/dependency closure only. No compilation, linking, KEXT loading, interrupt delivery, MMIO, power transition, media-bay/modem/SCC control, audio mux access or hardware validation is performed on PowerPC-Darwin.org.

Manifest: `patches/AppleHeathrow-122.0.3-snow-source.json`.
Regression: `tests/test_apple_heathrow_snow_source.py`.
