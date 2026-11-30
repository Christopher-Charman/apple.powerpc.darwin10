# AppleKeyLargo-172.3.1: promote the exact KeyLargo/K2 platform source

## Source identity

The active source at `src/powerpc/AppleKeyLargo-172.3.1/` is byte/mode-identical to the immutable Leopard donor:

```
tag AppleKeyLargo-172.3.1
commit d53ef3af164ee7f3323a46f1db01846e233b0f33
tree 68d7bb218f901a84316ca96561a2a1b11e6a6732
```

No source file is changed by this promotion.

The Apple OSS project produces four related KEXT targets: `AppleKeyLargo`, `AppleK2`, `IOKeyLargo` and `AppleK2Driver`.

## Existing PowerPC architecture contract

Every Development/Deployment/Default configuration of those four targets explicitly selects and validates PPC:

```
ARCHS = ppc;
VALID_ARCHS = ppc;
```

AppleKeyLargo, AppleK2 and IOKeyLargo also retain their big-endian build contract. No architecture widening is introduced.

## Snow Leopard XNU/IOKit continuity

The source uses APIs retained in Snow Leopard XNU:

- `KeyLargo : public AppleMacIO`;
- generated children use `AppleMacIODevice`;
- AppleKeyLargo/K2 providers are `IOPCIDevice`;
- `AppleK2Driver` is an `IOService` child of `AppleK2Device`;
- `AppleMacIO::createNub`, `processNub` and `publishBelow` remain present;
- `IOService::callPlatformFunction`, `publishResource`, `registerService`, power-management `joinPMtree` and `setPowerState` remain present;
- PPC DBDMA declarations/functions remain present in Snow XNU;
- the PCI configuration accessors used by K2 remain present in Snow `IOPCIFamily`.

The project matches the original Open Firmware/PCI hardware names (`Keylargo`, `K2-KeyLargo`, `K2-Keylargo`) and publishes K2 child devices for I²S, fans and SCC paths rather than introducing new matching.

## IOPlatformFunction dependency

`AppleKeyLargo` and `AppleK2` declare:

```
com.apple.driver.IOPlatformFunction >= 1.0.0
```

The active Snow reconstruction now materializes the exact AppleMacRISC2PE project carrying `IOPlatformFunction 1.8.7d5`, a PPC-only target used by Snow `AppleHWSensor` and `IOI2CFamily` as well.

KeyLargo's bundled `IOPlatformFunction.h` is an older declaration revision, but the class/iterator method surface it uses is compatible with the restored implementation. The restored implementation is a superset that includes later parser commands such as `kCommandMaskandCompare`; KeyLargo uses the common earlier command subset.

## Classification

The exact donor is materialized as first-class editable PowerPC working source after its core Snow XNU/IOKit and IOPlatformFunction dependency paths were reconciled.

This is not build or hardware acceptance. It does not prove KEXT linking, platform-function property parsing, clock/reset control, sleep/wake transitions, USB power state, watchdog operation, or attachment on KeyLargo/K2 hardware.

No compilation, KEXT loading, platform-function execution, clock/reset write or hardware validation is performed on PowerPC-Darwin.org.
