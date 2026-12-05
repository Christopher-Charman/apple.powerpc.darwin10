# libsecurity_apple_file_dl-36064: explicit PowerPC32 native targets

Apple's Snow Leopard `libsecurity_apple_file_dl-36064` tag is commit `9f4f9f697f98c2e6fc7eb5d99c6c09f14d0e5cbf`. The immutable 10.6.8 tree is `298dbd2f7521ee03c283c858413c9f12bc00be35`; its Xcode project blob is `42700b8622a7c3f531afb8b360b93c2d17a360d3`. The predecessor is `libsecurity_apple_file_dl-29159`, commit `03061ca55ebecd2f8bd98f0df6ec5adfd7d7f7da`.

Both predecessor and Snow projects inherit architecture for Development, Deployment and Default across the `security_apple_file_dl` framework and source-bearing `libsecurity_apple_file_dl` static library. For the PowerPC reconstruction, all six native configurations now set `ARCHS = ppc` and `VALID_ARCHS = ppc`. The three PBXProject configurations remain unchanged.

No implementation/header/resource blob, target dependency, install path, product name or File DL behavior changes. The resulting active tree is `9ae6f74d1b7d7cb4075f1b6f3325e8a5b7c07197`, based on canonical PowerPC commit `2446867ec552eca427df36dc2319b9aee0532962`.

Exact delta: `patches/libsecurity_apple_file_dl-36064-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_apple_file_dl-36064-ppc32-targets.json`.
Regression: `tests/test_libsecurity_apple_file_dl_36064_ppc32_targets.py`.

No compilation, linking, file-DL database operation, CSSM operation, framework/static-library loading or runtime validation is performed on PowerPC-Darwin.org.
