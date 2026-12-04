# libsecurity_pkcs12-40627: explicit PowerPC32 native targets

Apple's Snow `libsecurity_pkcs12-40627` tag resolves to commit `77790a4c732de91a2c22c6cd18c04ff44303a884`. The immutable release tree is `2a3e01de8c513a6116819bde2e56fdbc52a31084`; project blob `a1c3106fd5f95b942c5c8250518d90ff465d4add`. The PPC-era predecessor is `libsecurity_pkcs12-35752`, commit `873e7f0f9f8786cf639a9669d77c66f192e94247`.

Both native products—`security_pkcs12` framework packaging and source-bearing `libsecurity_pkcs12` static library—inherit architecture in Development, Deployment and Default. The active tree matched the Snow snapshot before this change.

All six native target configurations now set `ARCHS = ppc` and `VALID_ARCHS = ppc`. The three PBXProject configurations remain unchanged. No source/header/resource blob, product name, install path, dependency or optimization policy changes.

The resulting active tree is `2465cec622ac3e958c47969aa7a2a6869ad97d6f`, based on canonical PowerPC commit `a0b34c81a577ac946247621d81fa9733f38dec69`.

Exact delta: `patches/libsecurity_pkcs12-40627-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_pkcs12-40627-ppc32-targets.json`.
Regression: `tests/test_libsecurity_pkcs12_40627_ppc32_targets.py`.

No compilation, linking, PKCS#12 parsing/import/export, key handling, Security framework behavior or runtime validation is performed on PowerPC-Darwin.org.
