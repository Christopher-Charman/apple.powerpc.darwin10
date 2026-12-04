# libsecurity_utilities-55010: explicit PowerPC32 native targets

Apple's Snow `libsecurity_utilities-55010` source is commit `83f3206424643e3799d38d4f7808b2611f812c07`, pristine tree `ac77b4bbcfdcf67d2401aa3fc37207806467ba42`, project blob `5bb1f0a09509925445aad20dab328e4eeb3a8bcd`. The PPC-era predecessor is `libsecurity_utilities-38535`, commit `d3fef4fe4c5246f446452eaea05957afefca3c55`.

The `security_utilities` framework and source-bearing `libsecurity_utilities` static library each have four inherited configurations: Development, Deployment, normal with debug, and Default. The four PBXProject configurations and four DTrace aggregate configurations remain separate.

This change adds `ARCHS = ppc` and `VALID_ARCHS = ppc` to the eight native target configurations only. No implementation/header/resource blob, DTrace aggregate policy, target dependency, product name or install path changes.

The resulting active tree is `f0a2f2a27808c95a96a927733dfb7643fe659b6b`, based on canonical PowerPC commit `daa6b017167127e48b0e7b7f26d5761e38bd7aaf`.

Exact delta: `patches/libsecurity_utilities-55010-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_utilities-55010-ppc32-targets.json`.
Regression: `tests/test_libsecurity_utilities_55010_ppc32_targets.py`.

No compilation, linking, DTrace generation, Security utility behavior or runtime validation is performed on PowerPC-Darwin.org.
