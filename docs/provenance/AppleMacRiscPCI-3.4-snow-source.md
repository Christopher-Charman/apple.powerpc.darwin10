# AppleMacRiscPCI-3.4: promote the exact PowerPC PCI/DART donor

## Source identity

The active working source at `src/powerpc/AppleMacRiscPCI-3.4/` is byte/mode-identical to the immutable Leopard donor:

```
tag AppleMacRiscPCI-3.4
commit 3d82b8fa94ea285ecd88fc81b1497c669c5d2664
tree 66b304681d00e10789b6df51e97ce9d548144236
```

No source file is changed by this promotion.

## Existing architecture and matching

The KEXT already declares `VALID_ARCHS = ppc` and `OSBundleRequired = Root`. Its personalities cover the PowerPC platform PCI/IOMMU paths:

- `AppleMacDART` on `dart`;
- `AppleMacRiscAGP` on `uni-north` / `u3-agp`;
- `AppleMacRiscHT` on `u3-ht`;
- `AppleMacRiscPCI` on `bandit`, `uni-north` and `u3`;
- `AppleMacRiscPCIE` on `u4-pcie`;
- `AppleMacRiscVCI` on `chaos`.

The provider for those personalities is `IOPlatformDevice`. No hardware matching is widened.

## Snow Leopard PCI/AGP compatibility

The bridge classes subclass `IOPCIBridge`. Snow `IOPCIFamily-144` retains matching virtual signatures for:

- `start`, `configure`, `free`;
- `ioDeviceMemory` and `getBridgeSpace`;
- `configRead32/16/8` and `configWrite32/16/8`;
- `setDevicePowerState`;
- `createNub`;
- `saveDeviceState` / `restoreDeviceState`;
- the full bridge-side AGP contract: space creation/destruction, range allocator, status/reset, get space and commit/release memory.

The donor's AGP implementation therefore still overrides the corresponding Snow bridge API rather than an obsolete interface.

## Snow Leopard DART/IOMapper compatibility

`AppleDART` subclasses `IOMapper`. It implements the Snow mapper's required contract:

- `initHardware`;
- `iovmAlloc` / `iovmFree`;
- single-page, PPN-array and UPL-array `iovmInsert`;
- `mapAddr`.

Snow XNU adds later optional IOMapper facilities, including DMA-command allocation and bypass-mask handling, with base implementations; these do not make the donor abstract.

AppleDART directly calls `pmap_find_phys`. Snow XNU retains the PPC implementation and exports `_pmap_find_phys` through `config/System6.0.exports`, so this direct kernel dependency remains represented.

## Dependency versions

The donor declares `com.apple.iokit.IOPCIFamily >= 1.1`. The active Snow source is `IOPCIFamily-144` / module version 2.4.1, satisfying that source-level family dependency.

## Classification

The exact donor is materialized as first-class editable source in the PowerPC reconstruction. The immutable Leopard donor remains the comparison baseline.

This is source/API/export compatibility only. It does not establish successful KEXT compilation/linking, PCI config-cycle behavior, AGP/GART correctness, DART translation coherency, power-state restoration or hardware operation.

No compilation, KEXT loading, PCI configuration writes, AGP/GART/DART programming or hardware validation is performed on PowerPC-Darwin.org.
