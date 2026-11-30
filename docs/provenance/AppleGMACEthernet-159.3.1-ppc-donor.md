# AppleGMACEthernet-159.3.1: recover the Leopard PPC GMAC Ethernet donor

## Source identity

- Apple OSS project: `AppleGMACEthernet`
- tag: `AppleGMACEthernet-159.3.1`
- upstream commit: `216a3da0ee3c3ab4f55dec3d2bd9653598cc19fc`
- upstream tree: `0d6971c5cc48e9e4aee5c742e9f2c02ac9b3c500`
- repository snapshot: `src/releases/10.5.8/AppleGMACEthernet-159.3.1/`
- tracked blobs: 23

The imported repository subtree is exactly the upstream Apple Git tree.

## PowerPC networking role

The driver installs as:

`/System/Library/Extensions/IONetworkingFamily.kext/Contents/PlugIns/AppleGMACEthernet.kext`

and declares dependencies on `com.apple.iokit.IONetworkingFamily` and `com.apple.iokit.IOPCIFamily`.

Its matching and runtime source are machine-specific:

- the driver class is `UniNEnet : public IOEthernetController`;
- matching includes built-in `gmac` and `K2-GMAC`;
- the provider must be an `IOPCIDevice`;
- the driver waits for the `KeyLargo` service to perform PHY reset through the KeyLargo platform-function contract;
- MII/PHY handling, Uni-N register access and wake-on-LAN power control are implemented in the donor source.

This creates a direct source relationship to the already recovered MacRISC/KeyLargo platform layer rather than treating GMAC as a generic networking sample.

## Scope boundary

Snow Leopard retains later IONetworkingFamily/IOPCIFamily source, so donor admission does not establish KPI compatibility or authorize installing the Leopard KEXT unchanged. Promotion requires explicit comparison against the 10.6.8 networking/PCI interfaces and matching environment.

No compilation, interface activation, network traffic, PHY writes, KEXT loading or hardware validation is performed on PowerPC-Darwin.org.

## Promoted working source

The exact donor tree is now also materialized unchanged at `src/powerpc/AppleGMACEthernet-159.3.1/` after Snow Leopard IONetworkingFamily/IOPCIFamily API review. The donor snapshot remains immutable; the active-tree classification and validation boundary are recorded in `docs/provenance/AppleGMACEthernet-159.3.1-snow-source.md`.
