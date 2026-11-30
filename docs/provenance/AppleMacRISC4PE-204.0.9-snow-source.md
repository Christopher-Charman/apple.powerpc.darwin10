# AppleMacRISC4PE-204.0.9: promote the late PowerPC platform expert source

## Source identity

The active project at `src/powerpc/AppleMacRISC4PE-204.0.9/` is byte/mode-identical to the immutable Leopard donor:

```
tag AppleMacRISC4PE-204.0.9
commit 2da5ad05042ee400eee42c47542922b351f8281c
tree 83eef0342bb954fd7d8f999ea796f3e776586272
```

No Apple source is changed by this promotion.

The KEXT is `com.apple.driver.AppleMacRISC4PE`, version `2.0.4d9`, required at Root. The project contains the MacRISC4 platform expert, CPU driver, U3 platform service and power-tree helpers used by late G4/G5 systems.

## Snow Leopard XNU CPU/platform continuity

`MacRISC4CPU` subclasses `IOCPU`. Snow XNU retains matching CPU virtuals for:

- `start(IOService *)`;
- `getCPUName()`;
- `initCPU(bool)`;
- `quiesceCPU()`;
- `startCPU(vm_offset_t, vm_offset_t)`;
- `haltCPU()`;
- `signalCPU(IOCPU *)`;
- `enableCPUTimeBase(bool)`.

The source constructs and registers an `IOCPUInterruptController`; Snow XNU retains that class and its CPU-interrupt registration/property interfaces.

`MacRISC4PE` subclasses `ApplePlatformExpert`. Its principal overrides and power-tree hooks remain present in Snow XNU through `ApplePlatformExpert` / `IOPlatformExpert`, including:

- `start`;
- `platformAdjustService`;
- `callPlatformFunction`;
- `PMInstantiatePowerDomains`;
- `PMRegisterDevice`.

The source constructs `IOPMrootDomain`; Snow retains `IOPMrootDomain::construct()` and the power-management APIs used by the platform expert.

## Platform dependency closure

The MacRISC4 CPU source waits for and calls the machine services now represented in the active reconstruction:

- `KeyLargo` — exact AppleKeyLargo source is active;
- `AppleMPICInterruptController` — exact AppleMPIC source is active;
- PCI bridges — exact AppleMacRiscPCI source is active over Snow `IOPCIFamily-144`;
- `com.apple.driver.IOPlatformFunction` — the embedded PPC-only implementation from the exact MacRISC2 project is active;
- `AppleU3` — implemented inside this MacRISC4 project.

The project itself declares `com.apple.driver.IOPlatformFunction >= 1.0.0` and `com.apple.iokit.IOPCIFamily >= 1.1`.

## PPCI2CInterface dependency

MacRISC4 CPU timebase synchronization explicitly waits for:

```
PPCI2CInterface.i2c-uni-n
```

and calls the legacy platform-function names:

```
openI2CBus
closeI2CBus
setCombinedMode
setStandardSubMode
readI2CBus
writeI2CBus
```

This is not an obsolete interface in Snow public source. Snow IOGraphics, AppleHWSensor and IOI2C user code continue to consume `PPCI2CInterface` and its resources. The exact `AppleI2C-400.0.3` companion source is therefore restored separately under `src/powerpc/` and supplies the required provider/resource contract.

## Architecture boundary

The Development KEXT configuration explicitly declares:

```
VALID_ARCHS = ppc;
OTHER_CFLAGS = "-D_BIG_ENDIAN";
PER_ARCH_CPLUSPLUSFLAGS_ppc = "-mno-string";
```

Deployment and Default retain the big-endian/PPC-specific compiler settings but inherit architecture selection.

The CPU timebase path contains legacy 32-bit casts such as pointer-to-`UInt32` conversions before passing buffer addresses through platform-function arguments. This review therefore treats the project as a **PPC32 source baseline**. It does not assert that the KEXT is PPC64-safe and does not widen its architecture settings.

## External runtime-provider boundary

The CPU path may wait for the `IOPMU` resource / ApplePMU runtime service on PMU-backed machines. The concrete PMU provider source is not established by this promotion and remains a separate dependency-closure boundary.

## Classification

The exact donor is materialized as first-class editable source after source-level reconciliation of its XNU and currently recovered platform dependencies.

This is not build or hardware acceptance. It does not prove successful KEXT compilation/linking, secondary-CPU startup, interprocessor interrupts, CPU timebase synchronization, sleep/wake, U3 power sequencing or hardware operation.

No compilation, KEXT loading, CPU state manipulation, I²C transactions or hardware validation is performed on PowerPC-Darwin.org.
