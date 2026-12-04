# libsecurity_ocspd-55004: explicit PowerPC32 native targets

## Source identity

Apple's Snow Leopard `libsecurity_ocspd-55004` tag resolves to commit `48afca13d7305fc2b93c05c90fa8d811aa6c8c67`. The immutable 10.6.8 release tree is `33da1264b2a21dda67cc1b36bd9d7157d632e389`; its Xcode project blob is `10cba5ede35160d12570a283e096634fd9cf8b91`.

The immediately preceding Apple release is `libsecurity_ocspd-40592`, commit `e6ea41dd3cbf00aad248f7e31aa3bd7a8bdbbb96`. Its native targets also inherit architecture selection.

Before this correction the active tree matched Apple's Snow snapshot exactly.

## Target-selection gap

`libsecurity_ocspd.xcodeproj` contains two native products—`security_ocspd` (framework packaging) and source-bearing `libsecurity_ocspd` (static library)—plus a separate `MIG Interface` legacy target. Development, Deployment and Default for both native products contain no `ARCHS` or `VALID_ARCHS`.

## Correction

The six native target configurations now set `ARCHS = ppc` and `VALID_ARCHS = ppc`. The three PBXProject configurations and all three `MIG Interface` legacy configurations remain unchanged.

No implementation/header/MIG/resource blob, target dependency, install path, product name, optimization policy or version is changed. The resulting active tree is `77332325c6c623b2da83c8faffba7c80118fb37b`, based on canonical PowerPC commit `c7d75c9d11a8b2295e554c9a20b1ef83522b101f`.

Exact delta: `patches/libsecurity_ocspd-55004-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_ocspd-55004-ppc32-targets.json`.
Regression: `tests/test_libsecurity_ocspd_55004_ppc32_targets.py`.

## Verification boundary

The source regression pins the Snow release tree/project blob, verifies the exact project-only delta, requires PPC32 on the six native target configs, confirms the project and MIG legacy configs remain architecture-neutral, and verifies implementation/header/MIG blobs remain identical to the Snow release snapshot.

No compilation, linking, MIG generation, OCSP IPC/network traffic, certificate validation, framework/static-library loading or runtime validation is performed on PowerPC-Darwin.org.
