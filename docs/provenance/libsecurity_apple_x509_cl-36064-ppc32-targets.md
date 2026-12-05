# libsecurity_apple_x509_cl-36064: explicit PowerPC32 native targets

## Source identity

Apple's Snow Leopard `libsecurity_apple_x509_cl-36064` tag resolves to commit `4ea812ba1d5cefc1032d441412bbb28758434d5e`. The immutable 10.6.8 release tree is `aaa6b8c436199510aa6694d4ac95067ec62575db`; its Xcode project blob is `20d9ca1ebadc3591fdd4d6dde3acc0d816585ab8`.

The immediately preceding Apple release is `libsecurity_apple_x509_cl-29856`, commit `514434f6f852a7f62165712820df1f260790a16e`. Its project likewise inherits architecture. The predecessor→Snow source-delta audit found no material architecture/endian/pointer-width additions; the sole broad-filter hit was structure-local zero-initialization with `sizeof(algParams)`.

Before this correction the active tree matched Apple's Snow snapshot exactly.

## Target-selection gap

Three native products require representation: the `security_apple_x509_cl` framework, source-bearing `libsecurity_apple_x509_cl` static library, and installable `plugin_apple_x509_cl` bundle. Development, Deployment and Default for all three contain no `ARCHS` or `VALID_ARCHS`. The PBXProject configurations are also architecture-neutral.

## Correction

All nine native target configurations now set `ARCHS = ppc` and `VALID_ARCHS = ppc`. The three PBXProject configurations remain unchanged.

No implementation/header/resource blob, target dependency, install path, product name, plugin metadata, optimization policy or version is changed.

The resulting active tree is `275a5053847657fbbd464d3cfce7d5e26001bc3a`, based on canonical `PowerPC` commit `cca116d23699594c4dcdfac4d13de7ff1e494398`.

Exact delta: `patches/libsecurity_apple_x509_cl-36064-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_apple_x509_cl-36064-ppc32-targets.json`.
Regression: `tests/test_libsecurity_apple_x509_cl_36064_ppc32_targets.py`.

## Verification boundary

The source regression pins the pristine release tree/project blob, verifies the exact project-only mutation, requires PPC32 on all nine native configurations, keeps the project configurations architecture-neutral, and verifies all implementation/header/resource blobs remain identical to Apple's Snow snapshot.

No compilation, linking, certificate parsing, CL plugin loading, CSSM operation, Security behavior or runtime validation is performed on PowerPC-Darwin.org.
