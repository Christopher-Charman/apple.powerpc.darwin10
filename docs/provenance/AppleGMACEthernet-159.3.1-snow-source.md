# AppleGMACEthernet-159.3.1: promote the exact PPC donor into the Snow Leopard working tree

## Source identity

The active working source at `src/powerpc/AppleGMACEthernet-159.3.1/` is byte/mode-identical to the recovered Leopard donor:

```
tree 0d6971c5cc48e9e4aee5c742e9f2c02ac9b3c500
commit 216a3da0ee3c3ab4f55dec3d2bd9653598cc19fc
tag AppleGMACEthernet-159.3.1
```

No source file is changed by this promotion.

This differs from `IOI2CFamily-111.0.2`: AppleGMACEthernet is not pinned by the Darwin 10.6.8 superproject. It is a Leopard PPC donor promoted into the active reconstruction only after its source dependencies and principal driver API surface were reconciled against the Snow Leopard working tree.

## Snow Leopard API continuity reviewed

The driver remains an `IOEthernetController` subclass and its provider remains an `IOPCIDevice`. Snow Leopard retains:

- `IONetworkingFamily-65.2.1`, including `IOEthernetController`, `IONetworkController`, `IOEthernetInterface` and `IOMbufMemoryCursor`;
- `IOPCIFamily-144`, including `IOPCIDevice`;
- the IOKit work-loop, interrupt, timer, buffer-memory and user-client interfaces included by the driver.

The driver's principal network-controller overrides remain represented in the retained Snow Leopard headers, including enable/disable, output-queue creation, hardware-address access, promiscuous/multicast control, medium selection, packet-filter reporting, interface configuration and power-policy registration.

The mbuf cursor API used by the GMAC DMA path remains present in `IONetworkingFamily-65.2.1`.

The driver also waits for `KeyLargo` and invokes its platform-function contract to reset the Ethernet PHY and control the Uni-N Ethernet clock. That platform dependency is represented by the separately recovered KeyLargo/MacRISC donor layer; it is not silently treated as a 10.6.8 release member.

## Existing hardware scope

The promoted source retains its original machine matching and implementation:

- Uni-N / K2 GMAC matching;
- MII/PHY management;
- PCI provider path;
- wake-on-LAN power handling;
- KeyLargo PHY reset/platform functions.

No attempt is made here to widen hardware matching or replace the Snow Leopard networking families.

## Classification

This promotion makes the exact donor source first-class in the editable PowerPC reconstruction tree. It is therefore eligible for subsequent Snow-specific source corrections in `src/powerpc/` while the recovered donor remains immutable under `src/releases/10.5.8/`.

Promotion is **not** build acceptance. It does not prove that the KEXT compiles or links against the reconstructed tree, that KPI compatibility is complete, or that a GMAC interface attaches and passes traffic on PowerMac hardware.

No compilation, KEXT loading, PHY writes, network traffic or hardware validation is performed on PowerPC-Darwin.org.
