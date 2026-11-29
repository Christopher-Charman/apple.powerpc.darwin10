# JavaScriptCore-7533.20.20: restore PowerPC Snow Leopard architectures

Target: Apple's exact `JavaScriptCore-7533.20.20` 10.6.8 source, upstream commit `8d532c657322c00ed86263e6cb934a4c30123e81`, pristine tree `1363ec942d4789b195c8b541715983b3a392490b`. Before this change the tracked PowerPC working tree and immutable 10.6.8 snapshot had identical tree identities.

The component's shared base configuration already declares both `ppc` and `ppc64` valid, and its component configuration retains separate PPC32 and PPC64 exported-symbol contracts. The Debug/Release 10.6 selector nevertheless uses only `ARCHS_STANDARD_32_64_BIT`, which selects the Snow Leopard Intel 32/64 set. This leaves the component inconsistent with its own PPC contracts and with the already-restored adjacent WebKit 10.6 configuration.

Correction: change only the 10.6 architecture selector to `ARCHS_macosx_1060 = ppc ppc64 $(ARCHS_STANDARD_32_64_BIT);`. Keep the existing Intel standard expansion, 10.5 and 10.7 selectors, deployment target, valid-architecture set, and export-symbol files unchanged.

Apple predecessor `JavaScriptCore-6531.5` is pinned at `088a0565e25d0530e41047f5d01223e3b9cb599a` for lineage; the source family retains its earlier PPC-capable configuration contracts. Exact delta: `patches/JavaScriptCore-7533.20.20-ppc-debugrelease-arch.patch`; manifest: `patches/JavaScriptCore-7533.20.20-ppc-debugrelease-arch.json`.

The source-only regression guard verifies the exact pristine-to-working replacement and patch bytes, plus the existing PPC/PPC64 validity and exported-symbol contracts. No compilation, linking, framework loading, or browser/runtime testing is performed on PowerPC-Darwin.org.
