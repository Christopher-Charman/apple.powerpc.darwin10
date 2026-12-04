# libsecurity_mds-36495: explicit PowerPC32 native targets

## Source identity

Apple's Snow Leopard `libsecurity_mds-36495` tag resolves to commit `47cc3c862565b3a4554324bd2fa72cfafb9901b1`. The immutable 10.6.8 release tree is `4e96c111b05578d5761db700df7e9aaf4ca3301a`; its Xcode project blob is `47713797e31ef2bbdd07d2da7e679080838c5b6c`.

The immediately preceding Apple release is `libsecurity_mds-32820`, commit `d6459944e60bd32197b985c147ed607c5971aa36`. Its native targets likewise inherit architecture rather than selecting PowerPC explicitly.

Before this correction the active MDS tree matched Apple's Snow snapshot exactly.

## Target-selection gap

The project has two native products: `security_mds` (framework packaging) and source-bearing `libsecurity_mds` (static library). Development, Deployment and Default for both native targets contain no `ARCHS` or `VALID_ARCHS`; the three PBXProject configurations are also architecture-neutral.

In the PowerPC reconstruction, inherited Snow host architecture is not sufficient to guarantee a PPC slice. The target policy therefore needs to be explicit while preserving the 36495 implementation.

## Correction

Development, Deployment and Default for both native targets now set `ARCHS = ppc` and `VALID_ARCHS = ppc`. The PBXProject configurations remain unchanged.

No C/C++/header/resource blob, target dependency, install path, product name, framework/static-library behavior, optimization policy or version is changed.

The resulting active tree is `1c11139fa369a2b4521d416e7094af5267f601b5`, based on canonical PowerPC commit `45c19ce61537ee31e3ebbb77ac3f3b55728b86df`.

Exact delta: `patches/libsecurity_mds-36495-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_mds-36495-ppc32-targets.json`.
Regression: `tests/test_libsecurity_mds_36495_ppc32_targets.py`.

## Verification boundary

The source regression pins the pristine release tree/project blob, verifies the exact project-only mutation, requires PPC32 on all six native target configurations, keeps the three project configs architecture-neutral, and verifies all implementation/header blobs remain identical to Apple's Snow snapshot.

No compilation, linking, MDS database access, framework/static-library loading, Security framework behavior or runtime validation is performed on PowerPC-Darwin.org.
