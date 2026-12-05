# libsecurity_apple_cspdl-36064: explicit PowerPC32 native targets

## Source identity

Apple's Snow Leopard `libsecurity_apple_cspdl-36064` tag resolves to commit `97d5141419887c133bc5b905c05a26e78bcf689d`. The immutable 10.6.8 release tree is `5fa265636f76f88b605005fa09a768f0b0fe933e`; its Xcode project blob is `34dec6aef6974c52ccef0226066f46ea56f52b9f`.

The immediately preceding Apple release is `libsecurity_apple_cspdl-32466`, commit `73ac7c1955a910f1a8542d8582cd386e43b05a3d`. Both predecessor and Snow projects inherit architecture in all native configurations.

## Target-selection gap

The project has two native products: the `security_apple_cspdl` framework and source-bearing `libsecurity_apple_cspdl` static library. Each has Deployment, normal/debug/profile/all build-folder variants, and Default. None of those twelve native target configurations sets `ARCHS` or `VALID_ARCHS`.

For the PowerPC reconstruction, inherited Snow host architecture is insufficient to guarantee a PPC slice, including the SecurityPieces build-folder configurations.

## Correction

All twelve native target configurations now set `ARCHS = ppc` and `VALID_ARCHS = ppc`. The six PBXProject configurations remain unchanged.

No implementation/header/resource blob, target dependency, install path, product name, optimization policy, variant semantics, CSSM/CSP behavior or version is changed.

The resulting active tree is `da077a914ed8f27affec8fc659ed7a923fe8656f`, based on canonical PowerPC commit `9793f51ffd39c78a159052728fb4b44a8f6d4f8e`.

Exact delta: `patches/libsecurity_apple_cspdl-36064-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_apple_cspdl-36064-ppc32-targets.json`.
Regression: `tests/test_libsecurity_apple_cspdl_36064_ppc32_targets.py`.

## Verification boundary

The regression pins the pristine release tree/project blob, verifies the exact project-only mutation, requires PPC32 on all twelve native target configurations, keeps all six project configurations architecture-neutral, and proves every implementation/header blob remains identical to Apple's Snow snapshot.

No compilation, linking, CSSM/CSP operation, database access, cryptographic operation, framework/static-library loading or runtime validation is performed on PowerPC-Darwin.org.
