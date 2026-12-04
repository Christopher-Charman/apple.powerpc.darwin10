# libsecurity_smime-36873: explicit PowerPC32 native targets

Apple's Snow `libsecurity_smime-36873` source is commit `6d39a07ee53a8d6d9ac7c2d23ee6f426173c4f72`, pristine tree `551e84b848ef04f7a007eadc604e1ebc0b15d75d`, project blob `46390d19fbac8796c73a498745eeeadc84425fd3`. The PPC-era predecessor is `libsecurity_smime-32850`, commit `fd8ecfe2686d27ac56212f12947e7712eb07db06`.

The framework `security_smime` and source-bearing static library `libsecurity_smime` each have five inherited configurations: Development, Deployment, Build Folder, normal with debug, and Default. The five PBXProject configurations and five `Copy Open Source Docs` aggregate configurations are separate and remain untouched.

This change adds `ARCHS = ppc` and `VALID_ARCHS = ppc` to the ten native target configurations only. No C/C++/header/resource blob, target dependency, product name, install path, ECC/CMS implementation, or aggregate/project policy changes.

The resulting active tree is `3344b9035371d951923b7cc8172075ec12ad7372`, based on canonical PowerPC commit `0555af783082b5438959b14beed02e9114bc7815`.

Exact delta: `patches/libsecurity_smime-36873-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_smime-36873-ppc32-targets.json`.
Regression: `tests/test_libsecurity_smime_36873_ppc32_targets.py`.

Source review also confirmed the Snow ECC CMS shared-info path explicitly serializes the 32-bit `suppPubInfo` field through the big-endian conversion helper; this target-policy change does not alter cryptographic semantics.

No compilation, linking, CMS/SMIME encode/decode, ECC key agreement, certificate handling, Security framework behavior or runtime validation is performed on PowerPC-Darwin.org.
