# libsecurity_ssl-40581: explicit PowerPC32 native targets

Apple's Snow `libsecurity_ssl-40581` source is commit `852986b719ac8b14186bae7769022068b764f796`, pristine tree `5d6021ba0818869af8cdade05dd58e3096fe3e48`, project blob `d424c3cd8aa95b78619dcdeef67305bcef366103`. The PPC-era predecessor is `libsecurity_ssl-38500`, commit `2eb5d8ae07faaaf42767bebd19ea41f898e2f3fd`.

The `security_ssl` framework and source-bearing `libsecurity_ssl` static library each have Development, Deployment and Default configurations with inherited architecture selection. The three PBXProject configurations are separate and remain unchanged.

This change adds `ARCHS = ppc` and `VALID_ARCHS = ppc` to the six native target configurations only. No SecureTransport/TLS source/header/resource blob, target dependency, product name, install path, cryptographic policy or version changes.

The resulting active tree is `7511d946fb85bf726112f229d9f3247445f1db64`, based on canonical PowerPC commit `793fa07af86866764cb176776f780d44166c1e8a`.

Exact delta: `patches/libsecurity_ssl-40581-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_ssl-40581-ppc32-targets.json`.
Regression: `tests/test_libsecurity_ssl_40581_ppc32_targets.py`.

No compilation, linking, TLS handshake, certificate processing, cryptographic operation or runtime validation is performed on PowerPC-Darwin.org.
