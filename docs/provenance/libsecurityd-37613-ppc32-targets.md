# libsecurityd-37613: explicit PowerPC32 native targets

Apple's Snow `libsecurityd-37613` source is commit `fda373a12af057ded97001d7ba5ddf2825a4cfa1`, pristine tree `0bd14968e63e1435440f2d85d144246e1ef6f47f`, project blob `86dca8e13d9716ee5bfa9961e834ea1022e1b41b`. The PPC-era predecessor is `libsecurityd-36988`, commit `c93ad5b82c08adb8b3672f3a5423a0a620b690bb`.

Five native products—`securityd_client`, `libsecurityd_client`, `securityd_server`, `libsecurityd_server`, and `ucspc`—each have Development, Deployment and Default configurations with inherited architecture selection. Separate `generate mig` legacy configurations, `world` aggregate configurations, and PBXProject configurations are not native output targets.

This change adds `ARCHS = ppc` and `VALID_ARCHS = ppc` to the fifteen native target configurations only. The legacy, aggregate and project configurations remain unchanged. No C/C++/header/MIG/resource blob, target dependency, product name or install path changes.

The resulting active tree is `d665ebca23e051a9ec1e5a1094e5360dc0debc78`, based on canonical PowerPC commit `911a8ad1b46ff3bd7012637ddeec41a290ecb99b`.

Exact delta: `patches/libsecurityd-37613-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurityd-37613-ppc32-targets.json`.
Regression: `tests/test_libsecurityd_37613_ppc32_targets.py`.

Earlier source review also confirmed the Snow-added securityd IPC field is a `mach_port_t`, i.e. a fixed Mach-port-name ABI value rather than a host-pointer-width field. No IPC semantic change is made here.

No compilation, linking, MIG generation, Mach IPC, securityd client/server execution, authorization/database behavior or runtime validation is performed on PowerPC-Darwin.org.
