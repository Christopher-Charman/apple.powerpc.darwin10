# webdavfs-293.2: restore PPC64 NetFS plugin and private library

Target: Apple's exact `webdavfs-293.2` source in the 10.6.8 release inventory, upstream tag commit `9ec2900bb2eac0407910716a1c6f5da6ca56aaa1`, pristine source tree `08f072506c887565f1124dab9854c5a786ee74b6`.

Before this change the tracked PowerPC working tree was identical to the pristine 10.6.8 snapshot.

## Scope boundary

Apple's Leopard WebDAV executable, filesystem bundle and KEXT targets were PPC32/i386. Snow Leopard adds x86_64 to those targets, but there is no Leopard PPC64 lineage for them, so they remain unchanged.

Snow Leopard also introduces the NetFS `WebDAVPlugin` target and a private `webdavlib` static-library dependency. That pair has a distinct architecture inconsistency:

- `WebDAVPlugin` Development and Deployment explicitly declare `VALID_ARCHS = "ppc64 i386 ppc x86_64"`;
- both configurations select `ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1`;
- the target-local value of that macro is only `"x86_64 i386 ppc"`, which silently removes an architecture the same target declares valid;
- `WebDAVPlugin` links `libwebdavlib.a` and declares a PBX target dependency on `webdavlib`;
- the two `webdavlib` configurations use the same PPC64-excluding architecture macro.

The plugin source is a single `WebDAV_Mount.c` translation unit and the private library is `webdavlib.c`; neither contains architecture-specific x86/PPC or endian conditional source. The reviewed pointer-width uses are `size_t`, `CFIndex`, and normal system API types rather than 32-bit pointer encodings.

## Restoration

Only four configuration-local macro values are widened:

- `WebDAVPlugin` Development `5CDFF47A0E929DA900745F9B`;
- `WebDAVPlugin` Deployment `5CDFF47B0E929DA900745F9B`;
- `webdavlib` Development `8FBFB53D0F868C3B000B3B9B`;
- `webdavlib` Deployment `8FBFB53E0F868C3B000B3B9B`.

Each now defines:

```
ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc ppc64";
```

No legacy WebDAV tool, filesystem bundle, KEXT, agent, or UI target is widened.

The pristine 10.6.8 source remains unchanged. Exact delta: `patches/webdavfs-293.2-netfs-ppc64.patch`; machine-readable provenance: `patches/webdavfs-293.2-netfs-ppc64.json`.

`tests/test_webdavfs_netfs_ppc64.py` verifies the exact pristine-to-working project delta, the four-config scope, the existing PPC64 validity declaration on the plugin, the plugin-to-library target dependency, and the absence of architecture-specific source branches in the two affected source units.

No compilation, linking, NetFS loading, WebDAV mount, authentication, network, Finder, or hardware validation is performed on PowerPC-Darwin.org.

## Independent cumulative acceptance — 9 December 2026

The merged #146 correction is now independently rebound to the complete current component state by [`webdavfs-293.2-ppc-source-audit.md`](webdavfs-293.2-ppc-source-audit.md). The active tree is `9ca0e39bc4f8af84b6aecc14ff16e9e9dab0ca80`; pristine 10.6.8 remains `08f072506c887565f1124dab9854c5a786ee74b6`. Both contain 68 recursive entries and the sole differing leaf is `webdavfs.xcodeproj/project.pbxproj`; its delta remains exactly the four NetFS/plugin/private-library PPC64 macro widenings recorded above. No additional WebDAV source mutation is introduced by this acceptance.
