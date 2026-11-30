# AppleI2S-101.3.1: promote the exact PPC donor into the Snow Leopard working tree

## Source identity

The active working source at `src/powerpc/AppleI2S-101.3.1/` is byte/mode-identical to the recovered Leopard donor:

```
tag AppleI2S-101.3.1
commit 83ef7c9e83f99508661ccc40ebd89304b48f9e19
tree 3cb032ae988ea423494ccb629b17bc710ead7fab
```

No source file is changed by this promotion.

AppleI2S is not represented by a direct Darwin 10.6.8 superproject gitlink, so this is a reviewed donor-to-working-tree promotion rather than direct Snow Leopard source materialization.

## Snow Leopard provider/API continuity

The donor is a small platform KEXT built around `IOService`.

Its source:

- subclasses `IOService`;
- matches `IOProviderClass = AppleMacIODevice` and `IONameMatch = i2s`;
- walks the device-tree/service planes to locate the KeyLargo/K2 platform service;
- implements both `callPlatformFunction(const char *, ...)` and `callPlatformFunction(const OSSymbol *, ...)`;
- delegates register access to platform functions for KeyLargo/K2 I²S registers.

The Snow Leopard XNU working source retains:

- `IOService` and both `callPlatformFunction` overloads;
- the service/device-tree traversal APIs used by the donor;
- `AppleMacIODevice` in `IOKit/platform/AppleMacIODevice.h`;
- PPC exports for the platform-device class.

The corresponding KeyLargo/K2/MacRISC platform sources are already recovered as immutable donors. This promotion therefore makes the I²S service editable in the active reconstruction without inventing a new platform ABI.

## Architecture/build policy

The AppleI2S project does not carry a target-local x86-only architecture selector. It is a PowerPC machine-driver source whose matching and platform-register contract are specific to MacIO/KeyLargo/K2 hardware.

No architecture widening is introduced by this promotion.

## Classification

The exact donor is now first-class active source and may receive later Snow-specific corrections under `src/powerpc/`, while the recovered 10.5.8 tree remains the immutable comparison baseline.

This is not build acceptance. It does not prove successful KEXT compilation/linking, matching, I²S register access or audio operation on Snow Leopard PowerPC hardware.

No compilation, KEXT loading, register writes, audio I/O or hardware validation is performed on PowerPC-Darwin.org.
