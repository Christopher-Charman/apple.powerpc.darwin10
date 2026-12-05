# libsecurity_apple_x509_tp-55006: explicit PowerPC32 native targets

Apple's Snow Leopard `libsecurity_apple_x509_tp-55006` tag is commit `f045e74fe0ecbf8b2c557c9bc7bab88ae5e1282d`. The immutable release tree is `1b2487af9b899eda1e74230ebf123d7e91d3973f`; project blob `a7e412d6bc5d08096b99737537f337b0557cdb27`. The immediate predecessor `55005` is commit `7354b1d38a5a3ec7593db878ce6b048551c089d0` and uses the same inherited architecture layout. Its source delta adds no material architecture/endian/pointer-width changes.

The framework and source-bearing static library each have Development, Deployment and Default configurations with no `ARCHS` or `VALID_ARCHS`; project configurations are likewise inherited. All six native configs now set `ARCHS = ppc` and `VALID_ARCHS = ppc`. Project-level settings and every implementation/header/resource blob remain unchanged.

Resulting active tree: `836b7ed4b641db648b6ddd90abca534a0252905b`, based on `PowerPC` `254cecc6bb8b2678c89760ad011493c832ee51ae`.

Exact patch: `patches/libsecurity_apple_x509_tp-55006-ppc32-targets.patch`.
Manifest: `patches/libsecurity_apple_x509_tp-55006-ppc32-targets.json`.
Regression: `tests/test_libsecurity_apple_x509_tp_55006_ppc32_targets.py`.

No compilation, linking, trust evaluation, OCSP/CRL processing, framework/static-library loading or runtime validation is performed.
