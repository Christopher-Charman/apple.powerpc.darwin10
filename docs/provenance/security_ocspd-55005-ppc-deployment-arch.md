# security_ocspd-55005: restore PowerPC architecture selection

Target: Apple's exact `security_ocspd-55005` source in the 10.6.8 release inventory, upstream tag commit `e68060dec5de88a018f2c90ce2ac0bf400389a8c`, source tree `0602bb8a84bf4ffac9ae6506d0d6509be9f93f7e`. Before this edit the tracked PowerPC working tree exactly matched the pristine 10.6.8 snapshot.

The project explicitly retains `VALID_ARCHS = "i386 ppc x86_64";`, so PowerPC remains a declared valid target, but its Deployment configuration selects `ARCHS_STANDARD_32_64_BIT`. In the Snow Leopard/Xcode 3.2 build generation that standard selector is the Intel 32/64 set and prevents the declared PPC target from being selected.

Correction: set the affected Deployment configuration to `ARCHS = ppc`. No security implementation code is changed and the pristine release snapshot remains untouched. Exact delta: `patches/security_ocspd-55005-ppc-deployment-arch.patch`; manifest: `patches/security_ocspd-55005-ppc-deployment-arch.json`.

`tests/test_security_ocspd_55005_ppc_deployment_arch.py` verifies the exact release-to-working delta, patch bytes, selector count, retained PPC validity, and upstream pins. This is source-only validation; no compilation, signing, installation, or runtime security testing occurs on PowerPC-Darwin.org.
