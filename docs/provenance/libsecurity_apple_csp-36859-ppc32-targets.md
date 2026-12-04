# libsecurity_apple_csp-36859: explicit PowerPC32 native targets

Apple's Snow `libsecurity_apple_csp-36859` source is commit `f5ffb60bea170df145568755b6316a4ca034fb4a`, pristine tree `9cb95676aecd7e8d1a5ae4fe30e5692ddf5a32d5`, project blob `76e860d9d328b1cebd39c992ccddbc3372a339b4`. The PPC-era predecessor is `35205`, commit `b2a8843dbca9524a8229c7fad17e5a439b594724`.

The framework and source-bearing static-library targets each inherit architecture in Development, Deployment, Darwin and Default. This change adds `ARCHS = ppc` and `VALID_ARCHS = ppc` to those eight native configurations only; the four PBXProject configurations remain unchanged.

No C/C++/header/resource blob, dependency, product name or cryptographic implementation changes. The resulting active tree is `c0d207e6b2777ed3ff28a74621f084faf4ced9c5`, based on canonical PowerPC commit `474201f26e6275d9995078369a11eefe5577fb47`.

Exact delta: `patches/libsecurity_apple_csp-36859-ppc32-targets.patch`.
Regression: `tests/test_libsecurity_apple_csp_36859_ppc32_targets.py`.

No compilation, linking, CSP cryptographic operation, key handling or runtime validation is performed on PowerPC-Darwin.org.
