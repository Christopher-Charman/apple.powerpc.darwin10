# libsecurity_cdsa_utilities-36658: explicit PowerPC32 native targets

Apple's Snow Leopard `libsecurity_cdsa_utilities-36658` tag resolves to commit `31dd0d7102c545717b4d1a89ac479ce5144d9d24`. The immutable 10.6.8 release tree is `1cf25a29f8e1854a8fd01183afbdfb31b80e8dd4`; its Xcode project blob is `272a04c70ddf7604ac1500c8660cf5497b9fc6b1`. The PPC-era predecessor is `libsecurity_cdsa_utilities-33506`, commit `d42e1a713ce3f447fdd16f3191c9604afdc4ebbb`.

The predecessor and Snow projects inherit architecture for the `security_cdsa_utilities` framework, `libsecurity_cdsa_utilities` implementation library, and `Schemas` helper.

## Snow source-delta review

The `33506 → 36658` source delta is architecture-sensitive but already contains its own compatibility machinery. `acl_comment.cpp` explicitly handles historic ACL encodings across 4/8-byte pointer widths and byte orders. Snow also introduces `U32HandleObject` / `MappingHandle<uint32_t>` for 32-bit exported handles. On PPC32, `uintptr_t` and that handle type have the same width. This increment therefore does not alter source and does not claim PPC64.

## Correction and boundary

Development, Deployment and Default for the framework and source-bearing static library now set `ARCHS = ppc` and `VALID_ARCHS = ppc`.

The `Schemas` target remains architecture-neutral because its build phase is shell-script-only and has no source compilation phase. The PBXProject Development/Deployment/Default configurations are also unchanged.

No implementation/header/resource blob, dependency, install path, schema behavior, handle algorithm or ACL compatibility logic changes.

The resulting active tree is `94a393d1f11b8d029956961d447e5b6c7de4f607`, based on canonical PowerPC commit `4ee6b22a18e163ba2ee534a39e4f904aaa3780ed`.

Exact delta: `patches/libsecurity_cdsa_utilities-36658-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_cdsa_utilities-36658-ppc32-targets.json`.
Regression: `tests/test_libsecurity_cdsa_utilities_36658_ppc32_targets.py`.

No compilation, linking, CSSM handle exercise, ACL serialization exercise, schema generation, framework/static-library loading or runtime validation is performed on PowerPC-Darwin.org.
