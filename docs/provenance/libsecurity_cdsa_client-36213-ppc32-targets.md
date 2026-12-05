# libsecurity_cdsa_client-36213: explicit PowerPC32 native targets

Apple's Snow Leopard `libsecurity_cdsa_client-36213` tag is commit `5191f8b7c16e5abb67ba783a659f8bee31df8d23`; pristine release tree `dd1b05fa9f83e2e78a6f3543aabbe9fc6addb383`, project blob `5b8e46e216c4ffab074afe68d35ee0b9d6b9e588`. The predecessor `32432` is commit `588a46f49d4bb26952524b953488a37b17e2c5e5`; its source delta introduces no material architecture/endian/pointer-width additions.

The framework and source-bearing static library each inherit architecture in Development, Deployment and Default. All six native configs now set `ARCHS = ppc` and `VALID_ARCHS = ppc`; project configs remain unchanged. The static target's normal/debug/nopic variants and `-mdynamic-no-pic` policy are preserved.

Resulting active tree: `ae3573361b1426dcc3f5c8c1e8da19c8c9772395`, based on `PowerPC` `b34e43599a8e7224fff484f0a1fe33bb09fd3d9b`.

Exact patch: `patches/libsecurity_cdsa_client-36213-ppc32-targets.patch`.
Manifest: `patches/libsecurity_cdsa_client-36213-ppc32-targets.json`.
Regression: `tests/test_libsecurity_cdsa_client_36213_ppc32_targets.py`.

No compilation, linking, CSSM client calls, Security framework loading or runtime validation is performed.
