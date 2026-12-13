# Community reconciliation record — 8 December 2026

This record captures current MacRumors Snow Leopard PowerPC community evidence that is relevant to the canonical `PowerPC` source-restoration tree without treating community images, installer packages, runtime reports or unpublished changes as source acceptance.

## Current community delta

The live development thread reached posts #826–#842 on 8 December 2026.

- **B1 Combo Update 2:** barracuda156 published an experimental Combo Update 2 and said formal approval would follow testing on several systems. Permissions repair and the matching 10.6 SDK/developer tools were deferred to B2.
- **File sharing:** barracuda156 reported that ordinary file sharing worked since Update 1 but required a reboot after enabling it; that requirement was reported fixed in Update 2. Bluetooth file sharing was also reported fixed in Update 2. These are runtime reports, not source acceptance.
- **PPC64:** srp reported an approximately 30% JavaScript-performance advantage for Aurora in his PPC64 comparison and stated that his current Bun and Electron builds are PPC64-only. barracuda156 acknowledged PPC64 advantages in some cases and said restoring PPC64 support to 10.6 is an option if it becomes a material requirement. This reinforces the repository rule to review PPC32 and PPC64 separately where applicable rather than collapsing them into one architecture claim.
- **Project scope:** post #839 restated that community images are best-effort integration snapshots, while restoration of PowerPC and PowerPC64 compatibility in the Darwin 10 source base remains an independent open objective.
- **B2 source handoff:** in post #841, barracuda156 stated that everything changed for the OS would be open-sourced with B2, that the A5-to-B2 changes are documented and tractable, and that some intermediate-release material selected by educovas was not tracked but could be reconstructed if needed.

When the B2 source/diffs are published, reconcile them component-by-component against the then-current canonical `PowerPC` tree. Preserve exact lineage and provenance; do not import a B2 tree wholesale or treat image integration choices as automatically authoritative for the source baseline.

Thread: <https://forums.macrumors.com/threads/10-6-snow-leopard-powerpc-development.2439769/page-34>

## Owner scope update — 13 December 2026

The repository owner reports that @barracuda156 is using the A5 image as the base for Claude-assisted Beta image work, with a current emphasis on compatibility with modern MacPorts. That work is useful community integration evidence, but it is intentionally a different engineering objective from this repository's canonical source path.

The canonical `PowerPC` objective is to reconstruct the **official Snow Leopard base system** from pinned Apple Darwin 10 / Snow Leopard sources, exact Apple-superproject dependencies and bounded historical donors. A5/Beta image changes, modern MacPorts adaptations and other community integration choices may be compared component-by-component where source and provenance are available; they are not automatically authoritative over the Apple source baseline.

When canonical source/dependency closure reaches the compile-and-test stage, build, link and runtime validation is intended to move onto owner-controlled PowerPC systems attached to the homelab network. This preserves the repository's source-only boundary on PowerPC-Darwin.org while providing real G4/G5 compilation and hardware evidence later.

## TLS/CFNetwork package from post #842

Post #842 reports TLS 1.3 working on 10.6.8 through an optional compatibility change that installs OpenSSL 4 under a custom prefix and redirects CFNetwork's PowerPC slice through a shim. The author explicitly states that this is **not an OS fix** and will **not** be part of the B2 image or normal update series. Its intended consumers are legacy Apple applications such as Safari, WebKit and Mail; applications using independent modern TLS stacks do not require it.

The attached package supplied for inspection was:

- archive: `TLS-CFNetwork-2026.12.07.1.pkg.zip`
- archive SHA-256: `37d5b6ed93d965050b4af4a555e03a98b452b21add2d37a058f6d34d299e4367`
- inner installer: `TLS-CFNetwork-2026.12.07.1.pkg`
- installer SHA-256: `b69edc41c5780b8b75566873a221a20c4e8733e5d0158b0f802b717123113dbb`

The installer is a XAR package with two payloads:

### OpenSSL 4 payload

The package installs OpenSSL under `/usr/local/libexec/openssl4`. Its installed headers identify:

```text
OpenSSL 4.1.1 1 Dec 2026
```

The inspected executable and libraries are PowerPC Mach-O products:

- `bin/openssl`: `ppc_7400`, SHA-256 `57aade08fee10cbd21a81bf80e3a1d7ff887c3c8ce2beaded7b4a83d81d9d2a0`
- `lib/libssl.4.dylib`: PowerPC, SHA-256 `a2da59113ced73ee0922ba5062e150c0e3d02cb49ca21b182820b51cbf99c23c`
- `lib/libcrypto.4.dylib`: PowerPC, SHA-256 `39403f10cceca282be57a1f45ac0f8b41de95eefde1f53a25a47eac05db0b0b9`

The installer description says `cert.pem` contains Mozilla CA certificates sourced through curl on 3 December 2026.

### TLS shim / CFNetwork payload

The second payload contains:

- `/usr/lib/libtlsshim.dylib`: thin `ppc_7400` Mach-O dylib, SHA-256 `fde59ce5a3a8b90ecb3884e4134d0eddcfde6671d2a6a6f14412abcf44425886`
- a replacement universal CFNetwork binary under the installer's private staging area, SHA-256 `55ff202231893ce9eaaf8996cc4e9db7da7bca96d9f5a7172b0c3c141cd4adcc`
- installer, rollback and disable-control scripts
- a README describing the shim behavior

The package's README says the PowerPC CFNetwork slice is relinked to `/usr/lib/libtlsshim.dylib`. Static inspection of the shim shows that it exports the SecureTransport/SecTrust entry points used by CFNetwork and dynamically loads OpenSSL from `/usr/local/libexec/openssl4/lib`. The package supports `TLSSHIM_DISABLE`, `TLSSHIM_LOG`, `TLSSHIM_CAFILE` and a global `/private/var/db/tlsshim/disable` switch.

The postinstall script only replaces the expected B1 CFNetwork binary. It checks:

- expected B1 SHA-256: `1a3031ec1966fe45da3decd7326acaa9bcc3c4af06cb26afe8658a2807918298`
- replacement SHA-256: `55ff202231893ce9eaaf8996cc4e9db7da7bca96d9f5a7172b0c3c141cd4adcc`

It keeps the previous CFNetwork as `CFNetwork.B1`, atomically replaces the framework binary and rebuilds the PowerPC dyld shared cache. The supplied uninstall script restores that saved B1 binary and can optionally remove the OpenSSL payload.

## Source-restoration disposition

The inspected package contains **no source code for `libtlsshim.dylib` and no source/diff corresponding to the modified CFNetwork PowerPC slice**. It therefore cannot be promoted into the canonical Darwin 10 source-restoration tree as a source modification.

Repository treatment:

1. Do not commit the package, modified CFNetwork binary, shim dylib or OpenSSL binaries into `src/powerpc/`.
2. Retain this package analysis as external community/runtime evidence only.
3. If the shim source is published, assess it as a separately sourced compatibility component with its own license, provenance, consumers and validation boundary.
4. If source-level CFNetwork modifications or relink instructions are published, record them separately from the Apple OSS baseline and from B2 image-integration choices.
5. Do not claim TLS 1.3, Safari, WebKit or Mail runtime acceptance for the canonical source tree from this package alone; the package is tied by its installer to the B1 image and has not been reproduced from repository source here.

## B2 reconciliation trigger

The next community-to-source reconciliation event is publication of the promised B2 source/diffs. At that point:

- identify every changed component and exact source generation;
- compare each change against the then-current `src/powerpc/` component;
- preserve already-restored Darwin 10 fixes where they are stronger or more complete;
- import only source-supported changes with attributable provenance;
- keep binary-only, proprietary, packaging and runtime integration evidence separate;
- retain unresolved educovas/intermediate-release lineage as unresolved until reconstructed from evidence.

This keeps the public community integration stream useful without weakening the repository's source-first acceptance contract.
