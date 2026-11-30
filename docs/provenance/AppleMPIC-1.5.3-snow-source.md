# AppleMPIC-1.5.3: promote the exact PowerPC interrupt-controller donor

## Source identity

The active working source at `src/powerpc/AppleMPIC-1.5.3/` is byte/mode-identical to the recovered Leopard donor:

```
tag AppleMPIC-1.5.3
commit 2bb5e8d7c30f9a7bc078df493eaa99c992c06a38
tree 370a2e9ce18a1cc30458ea1120166a42e65e79b6
```

No source file is changed by this promotion.

AppleMPIC is not a Darwin 10.6.8 release-manifest member, so this is a reviewed donor-to-working-tree promotion rather than direct Snow Leopard source materialization.

## Snow Leopard interrupt-controller API continuity

The driver subclasses `IOInterruptController` and overrides the same principal methods present in Snow Leopard XNU:

- `getInterruptType(IOService *, int, int *)`;
- `handleInterrupt(void *, IOService *, int)`;
- the standard IOService `start(IOService *)` lifecycle.

It also calls `IOPlatformExpert::registerInterruptController` and `IOPlatformExpert::setCPUInterruptProperties`; both methods and implementations remain present in the Snow Leopard XNU source.

Its provider matching remains platform-specific:

- `AppleMacIODevice`;
- `IOPlatformDevice`;
- Open Firmware names `chrp,open-pic` / `open-pic`.

The Snow Leopard XNU tree retains the associated platform-device and interrupt-controller classes.

## Existing architecture contract

The AppleMPIC target already declares:

```
VALID_ARCHS = ppc;
OTHER_CFLAGS = "-D_BIG_ENDIAN";
```

so no architecture-selector change is required. The source also includes PowerPC processor-register support directly through `<ppc/proc_reg.h>`.

## Classification

This promotion makes the exact Apple interrupt-controller source first-class in the editable PowerPC reconstruction while preserving the Leopard donor as the immutable comparison baseline.

It does not claim interrupt-controller build/link success, correct vector delivery, HyperTransport interrupt behavior, sleep/wake restoration or hardware validation on G4/G5 systems.

No compilation, KEXT loading, interrupt manipulation or hardware validation is performed on PowerPC-Darwin.org.
