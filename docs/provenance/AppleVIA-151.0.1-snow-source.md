# AppleVIA-151.0.1: promote the exact PowerPC VIA donor

## Source identity

The active working source at `src/powerpc/AppleVIA-151.0.1/` is byte/mode-identical to the immutable Leopard donor:

```
tag AppleVIA-151.0.1
commit 3f60d1b889a22b3facf623975b5eab22bc2f3139
tree 606d2da2eb6b9d61e64a7b474c374ca3effba682
```

No source file is changed by this promotion.

## Existing architecture and matching

The AppleVIA KEXT already declares:

```
VALID_ARCHS = ppc;
OTHER_CFLAGS = "-D_BIG_ENDIAN";
```

and matches `via-pmu` / `via-cuda` through provider class `AppleMacIODevice`. No architecture or hardware matching is widened.

## Snow Leopard XNU continuity

The donor's core interfaces remain in Snow XNU:

- `AppleVIA : public IOService`;
- provider `AppleMacIODevice`;
- `mapDeviceMemoryWithIndex`;
- `registerInterrupt`, `enableInterrupt` and service registration;
- `callPlatformFunction` for the MacIO child-publication and bus-speed paths;
- `IOInterruptController` for the embedded VIA interrupt controller.

The donor interrupt controller overrides the same virtual interfaces Snow XNU exposes: `getInterruptHandlerAddress`, `handleInterrupt`, `disableVectorHard`, `enableVector` and `causeVector`. Snow uses `IOInterruptVectorNumber` for vector indices while the donor declares `long`; on the PPC target that typedef is compatible with the original 32-bit vector-number ABI used by the family.

The source also directly uses PowerPC processor-register headers, preserving its machine-specific scope.

## Classification

The exact donor is now first-class editable source in the PowerPC reconstruction. The immutable 10.5.8 donor remains the comparison baseline.

This is source/API promotion only. It does not establish successful KEXT build/link, correct CUDA/PMU interrupt delivery, device-tree preservation, bus-speed programming or hardware operation.

No compilation, KEXT loading, VIA register access, interrupt manipulation or hardware validation is performed on PowerPC-Darwin.org.
