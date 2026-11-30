# AppleI2C-400.0.3: restore the missing PPCI2CInterface companion source

## Source identity

The active working source at `src/powerpc/AppleI2C-400.0.3/` is byte/mode-identical to the recovered Leopard donor:

```
tag AppleI2C-400.0.3
commit 24566fc9341f8ea6e7a7b77e1e3552e567814d2e
tree 1ec00cff53444fce1999e382be93bfa66eddf607
```

No source file is changed by this promotion.

Apple did not republish AppleI2C in the public 10.6.8 project manifest. The Snow public source nevertheless retains direct consumers of its `PPCI2CInterface` class, header and resource names, so this is dependency closure rather than historical-source accumulation.

## Why AppleI2C and IOI2CFamily are companions

The earlier working assumption that Snow `IOI2CFamily-111.0.2` superseded AppleI2C is not supported by the source.

Apple's Leopard 10.5.8 release contains both:

- `AppleI2C-400.0.3`, implementing `PPCI2CInterface`;
- `IOI2CFamily-111.0.2`, the exact same IOI2CFamily source later referenced by the Snow 10.6.8 superproject.

Snow source still consumes the old interface:

- `IOGraphics-392.1/IOFramebuffer.cpp` includes `<IOKit/i2c/PPCI2CInterface.h>`, calls `openI2CBus`, `setCombinedMode`, `setStandardSubMode`, `readI2CBus`, `writeI2CBus`, `closeI2CBus`, and looks up `PPCI2CInterface.i2c-uni-n`;
- `IOI2CFamily-111.0.2/IOI2CUser/IOI2C.c` enumerates class `PPCI2CInterface` and searches the `PPCI2CInterface.i2c-mac-io`, `.i2c-uni-n`, `.pmu-i2c` and `.smu-i2c` resources;
- `AppleHWSensor-193` personalities use `PPCI2CInterface` as provider class;
- the recovered MacRISC4 CPU source waits for `PPCI2CInterface.i2c-uni-n` and invokes the same platform-function method names for U3 timebase synchronization.

The active IOI2CFamily source contains user-side compatibility structures and consumers but does not contain a `PPCI2CInterface` implementation. AppleI2C supplies that implementation and publishes the legacy resources through `publishResource(getResourceName(), this)`.

## AppleI2C runtime contract

The KEXT is:

- bundle `com.apple.driver.AppleI2C`;
- version `4.0.0d2`;
- `OSBundleRequired = Root`;
- service class `PPCI2CInterface : IOService`;
- user client `I2CUserClient : IOUserClient`.

Its personalities cover the original PPC machine I²C paths:

- MacIO `i2c` via `AppleMacIODevice`;
- PMU `pmu-i2c` via `AppleMacIODevice`;
- SMU `i2c` via `AppleSMUDevice`;
- Uni-N `i2c` via `IOPlatformDevice`.

The source publishes the legacy resource names and implements both direct C++ methods and `callPlatformFunction` dispatch for the bus open/close, mode, read/write and interrupt-registration operations consumed elsewhere in Snow source.

## Snow Leopard API continuity

Snow XNU retains the kernel interfaces AppleI2C uses, including:

- `IOService::waitForService` and `serviceMatching`;
- `mapDeviceMemoryWithIndex`;
- `registerInterrupt` / `unregisterInterrupt`;
- both `callPlatformFunction` forms;
- `IOUserClient::getTargetAndMethodForIndex`, including the PPC export.

Snow's System.kext also retains the legacy pseudoextension bundle identifiers `com.apple.kernel.iokit`, `com.apple.kernel.libkern` and `com.apple.kernel.mach`, so the donor's old-style OSBundleLibraries identifiers remain meaningful in the 10.6.8 kernel source.

## External provider boundary

The AppleI2C source also communicates with `ApplePMU` and matches `AppleSMUDevice`. Their concrete provider implementations are not established by this promotion. Snow public components independently reference those providers as well, so they remain separate runtime/source-closure dependencies rather than evidence that AppleI2C itself has been superseded.

MacIO/Uni-N source compatibility can be reviewed independently of PMU/SMU provider-source recovery.

## Architecture boundary

The old Project Builder project inherits architecture selection; it does not carry a target-local `ARCHS` or `VALID_ARCHS` declaration for the KEXT.

This promotion therefore makes **no** claim about PPC64 KEXT safety and does not widen architecture settings. The current evidence establishes a missing PPC compatibility-provider source, not a completed 64-bit kernel-driver port.

## Classification

The exact donor is now first-class editable source in the PowerPC reconstruction. The immutable Leopard donor remains the comparison baseline.

This is source/API/dependency compatibility only. It does not establish successful KEXT compilation/linking, PMU/SMU provider availability, I²C arbitration, interrupts, register access or hardware operation.

No compilation, KEXT loading, I²C transactions or hardware validation is performed on PowerPC-Darwin.org.
