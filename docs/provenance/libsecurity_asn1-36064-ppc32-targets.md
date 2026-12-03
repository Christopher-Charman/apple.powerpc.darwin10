# libsecurity_asn1-36064: select PPC32 in both targets

Apple's published 10.6.8 `libsecurity_asn1-36064` tree is preserved unchanged at `src/releases/10.6.8/libsecurity_asn1-36064` (Git tree `44965932028c948b4c147af2e5fc53ba045597d8`). The `aosm/libsecurity_asn1` mirror's `36064` tag resolves to commit `08e7ece51545ab82d0ac39271fba3877565ca548` with the same tree. The tracked PowerPC working tree matched that snapshot before this edit; its Xcode project blob was `6f63ec0070ac661877797fc19fbbed2d724a34d2`.

The PPC-compatible predecessor tag `29908` (mirror commit `cdaf95b80c55e59f6af48286d60c7f2c31ec66d9`) has the same `lib/prcpucfg.h` blob, `dc0f512c25ef97cf97e03da5c5d78327bc0117e0`. That configuration declares big-endian data, a four-byte `long`, and four-byte pointer alignment. Version 36064 retains it. Both versions leave `ARCHS` and `VALID_ARCHS` unset in the three framework and three static-library target configurations. That inherited architecture selection does not express the 32-bit PPC contract and can select an incompatible 64-bit or Intel architecture on Snow Leopard-era Xcode hosts.

The working Xcode project now sets `ARCHS = ppc` and `VALID_ARCHS = ppc` in Development, Deployment, and Default for both targets. No C or C++ code or pristine release file changes. The exact project delta is `patches/libsecurity_asn1-36064-ppc32-targets.patch`; the tag and tree pins are in `patches/libsecurity_asn1-36064-ppc32-targets.json`.

`tests/test_libsecurity_asn1_36064_ppc32_targets.py` checks the exact release-to-working delta, patch bytes, target selector count, unchanged NSPR header, and upstream pins. The dedicated workflow runs only that Python source inspection. No compilation, linking, installation, or runtime behavior is claimed.

Sources: [Apple Open Source releases](https://opensource.apple.com/releases/); [36064 mirror tag](https://github.com/aosm/libsecurity_asn1/tree/36064); [29908 mirror tag](https://github.com/aosm/libsecurity_asn1/tree/29908).
