# SecurityTool-40596: restore PowerPC architecture selection

Target: Apple's exact `SecurityTool-40596` source in the 10.6.8 release inventory, upstream tag commit `0821f89bc27b47b463a104238d75f01e745ffba5`, source tree `c256017e7ef077237a0b49183ac989376e8f4387`. Before this edit the tracked PowerPC working tree exactly matched the pristine 10.6.8 snapshot.

The project explicitly retains `VALID_ARCHS = "i386 ppc x86_64";`, so PowerPC remains a declared valid target, but its Development and Deployment configurations select `ARCHS_STANDARD_32_64_BIT`. In the Snow Leopard/Xcode 3.2 build generation that standard selector is the Intel 32/64 set and prevents the declared PPC target from being selected.

Correction: set Development, Deployment, `normal with debug`, and `Default` target configurations to `ARCHS = ppc`. The latter two previously inherited an unspecified architecture, and `Default` is selected by both target and project configuration lists; explicit selection removes dependence on host/Xcode defaults. No security implementation code is changed and the pristine release snapshot remains untouched. Exact delta: `patches/SecurityTool-40596-ppc-arch.patch`; manifest: `patches/SecurityTool-40596-ppc-arch.json`.

The 1 December 2026 source review compared all 65 component blobs with Apple’s official `SecurityTool-40596` tag: the pristine tree is byte-identical, and the only active-tree difference before this follow-up was the two-configuration patch above. Apple’s `SecurityTool-40418` and PPC-era `SecurityTool-36956` tags supplied predecessor comparisons; their implementation changes show no architecture conditional requiring a CLI code rollback. The remaining gap was the two unpinned target configurations, including the selected default.

`tests/test_SecurityTool_40596_ppc_arch.py` verifies the exact release-to-working delta, patch bytes, four PPC selectors, retained PPC validity, default selection, and upstream pins. This is source-only validation; no compilation, signing, installation, or runtime security testing occurs on PowerPC-Darwin.org.
