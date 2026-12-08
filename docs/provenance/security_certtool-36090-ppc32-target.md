# security_certtool-36090: explicit PowerPC32 executable target

Apple's Snow Leopard `security_certtool-36090` tag object is
`f5c5e44e339140e18bc5cb1cf2dcab08f74e0fb4` and resolves to commit
`ff558ff09aa0cd5a914a2d9b265d702dafd179dd`. The immutable 10.6.8
release tree is `01cc67e5318982be96af28751d69d479ed71e35c`; its Xcode project
blob is `19d1652a024ae8c1024666f8fb547f51653d97a9`.

The PPC-era predecessor is `security_certtool-31828`, commit
`8bdd678b22205548893de536d3d88f7a7fdec12d`. The 31828 → 36090
implementation delta was reviewed across `CertTool.cpp`, `CertUI.cpp`
and `CertUI.h`. It adds ECDSA key/signature options, derive key usage and
const-correctness/UI changes; no CPU-family selector, endian specialization,
pointer-width policy or architecture-specific ABI branch is introduced.

The Snow Xcode project has one native executable target, `certtool`
(`4CA1FEB5052A3C6D00F22E42`, `com.apple.product-type.tool`). Its
Development, Deployment and Default native configurations inherit architecture
and contain neither `ARCHS` nor `VALID_ARCHS`. For the PowerPC
reconstruction those three native configurations now set:

```
ARCHS = ppc;
VALID_ARCHS = ppc;
```

The three PBXProject configurations remain unchanged. No implementation,
header, documentation, build phase, framework dependency, install path or
certificate/key/keychain behavior changes.

The resulting active component tree is
`87843a3b8171196765ba7b4ba755bf16c74dac66`; the patched project blob is
`77e7cbf01e4f11d4132dd40f202d6649306f850b`.

Exact delta:
`patches/security_certtool-36090-ppc32-target.patch`.

Machine-readable record:
`patches/security_certtool-36090-ppc32-target.json`.

Regression:
`tests/test_security_certtool_36090_ppc32_target.py`.

No compilation, linking, certificate generation/import, keychain mutation,
CSSM operation or runtime validation is performed on PowerPC-Darwin.org.
