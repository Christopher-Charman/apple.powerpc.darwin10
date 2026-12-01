# AppleMediaBay-102.3.1: promote the PowerPC media-bay working source

## Source identity and working-tree delta

The immutable donor remains Apple tag `AppleMediaBay-102.3.1`, commit
`2f18caea5c4999ff19e6ffeabba697673a938823`, tree
`adc63cb839c28807c76bc06e41515f0f42073d00` with six blobs.

The active working source is `src/powerpc/AppleMediaBay-102.3.1/`, tree
`dd2817150531846230775bd012e99a9fe3d8abe5`.

All `.cpp` and `.h` blobs are byte-identical to the donor. The only changed
blob is `AppleMediaBay.xcodeproj/project.pbxproj`.

## PowerPC build-policy correction

The 2007 Xcode project did not explicitly constrain architecture in its
Development, Deployment or Default target configurations. The PowerPC working
tree adds to all three:

```
ARCHS = ppc;
VALID_ARCHS = ppc;
```

The legacy `.pbproj` is retained unchanged as historical project metadata; the
Snow Leopard working target is represented by the Xcode project.

The exact donor-to-working delta is retained in
`patches/AppleMediaBay-102.3.1-ppc-arch.patch`.

## Snow Leopard source/API continuity

The active Snow XNU tree retains the driver contracts used by MediaBay:

- `AppleMacIODevice::compareName` and `getResources`;
- IOService `probe`, `start`, `stop`, `terminate`, `messageClient`;
- `PMinit`, `PMstop`, `joinPMtree`, `registerPowerDriver` and the
  `setPowerState(unsigned long, IOService *)` callback;
- `AppleMacIO` / `AppleMacIODevice` platform classes.

The active Snow `IOATAFamily-251.0.1` retains both
`kATARemovedEvent` and `kATAMediaBaySocketString`, which the ATA nub uses
during removal.

The active `AppleKeyLargo-172.3.1` source creates the
`"powerMediaBay"` platform-function symbol and implements
`AppleKeyLargo::powerMediaBay`; MediaBay invokes that exact function through
its MacIO provider.

## Classification

This promotion makes the MediaBay controller and ATA nub first-class editable
PowerPC working source with deterministic PPC build selection. It does not prove
driver linking, device-tree matching on every machine, ATA child reattachment,
safe ejection sequencing, sleep/wake bay power state or hardware behavior.

No compilation, media insertion/ejection, ATA I/O, platform-function execution,
KEXT loading or hardware validation is performed on PowerPC-Darwin.org.
