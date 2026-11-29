# less-22: restore PowerPC release architecture

Target: Apple's exact `less-22` source included in the repository's 10.6.8 release snapshot, upstream tag commit `70cb480a2aeee958038dd54210806c7669f0caa9`, source tree `bb09b47b6a5e55dfa11f62bbd13a5bf48e3b5af5`. Before this change the tracked PowerPC working tree and pristine release snapshot had the same tree identity.

The Snow Leopard project selects `ARCHS_STANDARD_32_64_BIT` in two effective locations: the shared `BSD.xcconfig` and the PBX project Release configuration. In Xcode 3.2 that standard selector is Intel-only, so it prevents a PowerPC build even though the individual command targets retain `GCC_MODEL_TUNING = G5` and the source is not being replaced with a donor implementation.

Correction: select `ARCHS = ppc` in those two release configuration points. The pristine `src/releases/10.6.8/less-22/` snapshot remains unchanged. Exact delta: `patches/less-22-ppc-arch.patch`; manifest: `patches/less-22-ppc-arch.json`.

`tests/test_less_ppc_arch.py` verifies the exact release-to-working delta, patch bytes, source tree/commit pins and removal of the Intel-only selector from the working release configuration. The source-graph workflow runs the test. This is source-only restoration: no compilation, linking or hardware validation is performed on PowerPC-Darwin.org.
