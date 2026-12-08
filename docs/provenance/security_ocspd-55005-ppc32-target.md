# security_ocspd-55005: PPC32 native executable target

Apple's Snow Leopard `security_ocspd-55005` tag object is
`61bea20d37eedbaaad3977709118c578c11c5218` and resolves to commit
`e68060dec5de88a018f2c90ce2ac0bf400389a8c`. The immutable 10.6.8
release tree is `0602bb8a84bf4ffac9ae6506d0d6509be9f93f7e`;
its project blob is `05e32d65a5a3d2f7969f2bf6cc9dd3d153433972`.

Snow's lineage is `security_ocspd-36090` through 10.6.6,
`security_ocspd-40592` in 10.6.7, and `security_ocspd-55005` in
10.6.8. The PPC-era 10.5.8 predecessor is `security_ocspd-32148`,
tag object `01bfefbb1bdf13ae773bd1c0260ee2457bcfa6d0`, commit
`91d341c404137f34d8c9a0b3bff4074b1fdc541d`.

The 32148→55005 source delta is substantial, particularly the asynchronous
OCSP/CRL network path. It was reviewed for CPU-family, byte-order and
pointer-width assumptions. The changed code introduces native-width
`size_t` and CoreFoundation `CFIndex` accounting (including response
lengths and stream byte counts); no `__i386__`, `__x86_64__`,
`__ppc__` or `__ppc64__` implementation split is introduced. The Snow
source remains intact.

## Superseding the earlier Deployment-only workaround

PR #114 changed the PBXProject Deployment configuration from
`ARCHS_STANDARD_32_64_BIT` to `ppc`. That bounded the release build but
left the source-bearing native target architecture inherited in Development
and Default and placed the PowerPC policy at project scope.

The current Security-project convention is narrower and deterministic:
architecture belongs on the source-bearing native product, while PBXProject
settings remain Apple's original policy.

The sole native executable target `ocspd`
(`051BDB7E069B379F00F9D07E`,
`com.apple.product-type.tool`) owns Sources, Frameworks and CopyFiles
phases. Its Development, Deployment and Default configurations now set:

```
ARCHS = ppc;
VALID_ARCHS = ppc;
```

The PBXProject Development, Deployment and Default configurations are restored
to the exact pristine 10.6.8 settings, including
`ARCHS = "$(ARCHS_STANDARD_32_64_BIT)"` and
`VALID_ARCHS = "i386 ppc x86_64"` in project Deployment.

The resulting active component tree is
`81443d456fda3dc68ba1098c21d041a9bb0b4d0e`; the project blob is
`03909179cda156cea5168b101b788ea00ea18f77`. No implementation,
header, launchd plist or manpage bytes differ from the 10.6.8 release tree.

This supersedes the former Deployment-only current-state record from PR #114;
that evidence remains available in Git history but is removed from the live
provenance set so only the normalized native-target policy is current.

Exact current delta:
`patches/security_ocspd-55005-ppc32-target.patch`.

Machine-readable record:
`patches/security_ocspd-55005-ppc32-target.json`.

Regression:
`tests/test_security_ocspd_55005_ppc32_target.py`.

No compilation, linking, code signing, OCSP/CRL network operation, cache
mutation or runtime validation is performed on PowerPC-Darwin.org.
