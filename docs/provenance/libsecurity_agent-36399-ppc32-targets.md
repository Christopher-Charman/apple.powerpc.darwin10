# libsecurity_agent-36399: explicit PowerPC32 native targets

Apple's Snow `libsecurity_agent-36399` source is commit `e59dd1ade7a2b8f160bd01680d7ba942cf2c27b7`, pristine tree `8e1128e00519c982a54cd19b2043c6518f9f66e0`, project blob `99900f2b8d077bf11ad41d908e5662d4840ad3b4`. The PPC-era predecessor is `libsecurity_agent-32091.1`, commit `b454ba4356ae057451721b64916cd25618a5a368`.

Four native products—client/server framework packaging and their source-bearing static-library targets—inherit architecture in Development, Deployment and Default. Separate `generate mig`, `world`, and PBXProject configurations remain non-native boundaries.

This change adds `ARCHS = ppc` and `VALID_ARCHS = ppc` to the twelve native configurations only. No source/header/MIG/resource blob, target dependency, install path or product name changes.

The resulting active tree is `5a1f93d8cd23dea5ebd38e3f804a34d6b0b1535f`, based on canonical PowerPC commit `c39a64b763a2f1f1bab7b3c7fcd31bfaf33690b5`.

Exact delta: `patches/libsecurity_agent-36399-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_agent-36399-ppc32-targets.json`.
Regression: `tests/test_libsecurity_agent_36399_ppc32_targets.py`.

No compilation, linking, MIG generation, SecurityAgent IPC/UI behavior, authorization prompting or runtime validation is performed on PowerPC-Darwin.org.
