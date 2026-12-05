# libsecurity_authorization-36329: explicit PowerPC32 native targets

Apple's Snow Leopard `libsecurity_authorization-36329` tag resolves to commit `8ca6a687bf287ada1dda6bb8f0436322828c5078`. The immutable 10.6.8 release tree is `40f5fad125de2f87cc470f6106670bc3e7c6e8ae`; its Xcode project blob is `f66e65dcca21345fbf1c7cd08e4289f4c2d9f9cd`. The PPC-era predecessor is `libsecurity_authorization-32564`, commit `363b941e7aee3af2e5e8ca1b0fa65e859b651a7b`.

The `32564 → 36329` source delta was reviewed for architecture, endian, pointer-width, raw-memory and Mach/audit-sensitive changes; no material PowerPC-specific source adaptation was identified. Both projects inherit architecture in Development, Deployment and Default for the `security_authorization` framework and source-bearing `libsecurity_authorization` static library.

For the PowerPC reconstruction, those six native configurations now set `ARCHS = ppc` and `VALID_ARCHS = ppc`. The three PBXProject configurations remain unchanged. No implementation/header/resource blob, target dependency, install path, authorization database semantics or trampoline behavior changes.

The resulting active tree is `a8297ae33f995513c8e722cab3703d10ea999f37`, based on canonical PowerPC commit `78df87d4810c8a10936dfc81c4a4d32ee494957a`.

Exact delta: `patches/libsecurity_authorization-36329-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_authorization-36329-ppc32-targets.json`.
Regression: `tests/test_libsecurity_authorization_36329_ppc32_targets.py`.

No compilation, linking, authorization database access, trampoline execution, framework/static-library loading or runtime validation is performed on PowerPC-Darwin.org.
