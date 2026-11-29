# distcc-1607: restore PowerPC Xcode architecture selection

Target: Apple's exact `distcc-1607` source in the 10.6/10.6.8 release inventory, upstream tag commit `2f9200b529caaa1def113e6f7131d85816d52955`, source tree `8a0f7d2f31ae5e531b62fb9470c55bddd30e5ad5`. Before this edit the tracked PowerPC working tree exactly matched the pristine 10.6.8 snapshot.

The source's `Common.make` still declares `RC_ARCHS = ppc i386 x86_64` and derives compiler architecture flags from that list. The Xcode project nevertheless overrides its project BuildAndIntegration, Debug and Release configurations with `ARCHS_STANDARD_32_BIT` or `ARCHS_STANDARD_32_64_BIT`, and repeats the Intel-only 32/64 selector in the Config Files and legacy distcc Debug configurations. Those Snow Leopard-era standard selectors do not select PowerPC in Xcode 3.2.

Correction: replace the five explicit standard-macro overrides with `ARCHS = ppc`. This does not alter distcc implementation code, `Common.make`, or the pristine release tree. Release/build configurations that do not carry a target override inherit the corrected project architecture. Exact delta: `patches/distcc-1607-ppc-xcode-arch.patch`; manifest: `patches/distcc-1607-ppc-xcode-arch.json`.

`tests/test_distcc_ppc_xcode_arch.py` verifies the exact release-to-working delta, patch bytes, upstream pins, five corrected selectors, and the retained `RC_ARCHS = ppc i386 x86_64` source contract. This is source-only validation; no compilation or distributed-build execution occurs on PowerPC-Darwin.org.
