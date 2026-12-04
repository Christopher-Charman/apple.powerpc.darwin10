# libsecurity_sd_cspdl-35752: explicit PowerPC32 native targets

Apple's Snow source is `libsecurity_sd_cspdl-35752`, commit `c0796e0800519adabf16617dab001d1e1d09476d`, pristine tree `e6293f06b9e250ce15540635e760b94c2e80d7dd`. The PPC-era predecessor is `34101`, commit `ffb0a7d9a1d9d2bc13ab3c02ae3942a8f1f3c10a`.

The active tree before this target-policy change is `e59abee642234fef76a217d2798fe56db42babc8`, because PR #262 already accepted one Apple-later-matched source correction in `lib/SDDLSession.cpp` (release blob `3248a244...`, active blob `0dcaf033...`). That accepted source change is preserved exactly.

The XML PBX project contains seven configurations for each native product, `security_sd_cspdl` and source-bearing `libsecurity_sd_cspdl`: Deployment, normal/debug/profile/all from build folder, normal with debug, and Default. All fourteen configurations inherit architecture. The seven PBXProject configurations also inherit architecture.

This change adds `ARCHS = ppc` and `VALID_ARCHS = ppc` to all fourteen native configurations only. PBXProject configurations remain unchanged. No new source/header/MDS/resource blob is modified.

The cumulative active tree becomes `9cd8f8d57fa33612ee2e115321cae916ca71765d`, based on canonical PowerPC commit `e6770e93258d7ac2a048f52fbb44ed1f1d9487d4`.

Exact target-policy delta: `patches/libsecurity_sd_cspdl-35752-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_sd_cspdl-35752-ppc32-targets.json`.
Regression: `tests/test_libsecurity_sd_cspdl_35752_ppc32_targets.py`.

No compilation, linking, tokend/CSPDL database access, Security framework behavior or runtime validation is performed on PowerPC-Darwin.org.
