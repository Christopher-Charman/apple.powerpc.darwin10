# WebCore-7533.21.1: restore PowerPC Snow Leopard architectures

Target: Apple's exact `WebCore-7533.21.1` 10.6.8 source, upstream commit `e59c84f075591d8b912deb5adad17f1a26e96233`, pristine tree `4520069ae8765a652c9793cd09a8f760e00c33e2`. Before this change the tracked PowerPC working tree and immutable 10.6.8 snapshot had identical tree identities.

The component's shared base configuration already declares both `ppc` and `ppc64` valid, and its component configuration retains separate PPC32 and PPC64 exported-symbol contracts. The Debug/Release 10.6 selector nevertheless uses only `ARCHS_STANDARD_32_64_BIT`, which selects the Snow Leopard Intel 32/64 set. This leaves the component inconsistent with its own PPC contracts and with the already-restored adjacent WebKit 10.6 configuration.

Correction: change only the 10.6 architecture selector to `ARCHS_1060 = ppc ppc64 $(ARCHS_STANDARD_32_64_BIT);`. Keep the existing Intel standard expansion, 10.5 and 10.7 selectors, deployment target, valid-architecture set, and export-symbol files unchanged.

Apple predecessor `WebCore-6531.9` is pinned at `b4d3f88963e7e250e40aeaa3861f9e0153ba7e69` for lineage; the source family retains its earlier PPC-capable configuration contracts. Exact delta: `patches/WebCore-7533.21.1-ppc-debugrelease-arch.patch`; manifest: `patches/WebCore-7533.21.1-ppc-debugrelease-arch.json`.

The source-only regression guard verifies the exact pristine-to-working replacement and patch bytes, plus the existing PPC/PPC64 validity and exported-symbol contracts. No compilation, linking, framework loading, or browser/runtime testing is performed on PowerPC-Darwin.org.
