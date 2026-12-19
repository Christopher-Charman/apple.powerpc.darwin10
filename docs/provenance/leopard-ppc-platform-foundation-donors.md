# Leopard PPC platform-foundation donor layer

These sources recover the machine-initialization layer used by late PowerPC Macs and are retained as exact Mac OS X 10.5.8 donor snapshots. Apple did not publish them as Mac OS X 10.6.8 OSS release members, so none is silently reclassified as Snow Leopard source and none is promoted into `src/powerpc/` by this admission.

| Project | Apple tag | Upstream commit | Exact tree | Blobs |
| --- | --- | --- | --- | ---: |
| AppleMacRISC2PE | `AppleMacRISC2PE-187.0.5` | `a47009027ed6522bf20bf0c367519bfd0450d251` | `3f27ade4fda1d317cd8e38fd9ac78594a6d89cb8` | 30 |
| AppleMacRISC4PE | `AppleMacRISC4PE-204.0.9` | `2da5ad05042ee400eee42c47542922b351f8281c` | `83eef0342bb954fd7d8f999ea796f3e776586272` | 13 |
| AppleMacRiscPCI | `AppleMacRiscPCI-3.4` | `3d82b8fa94ea285ecd88fc81b1497c669c5d2664` | `66b304681d00e10789b6df51e97ce9d548144236` | 4 |
| AppleKeyLargo | `AppleKeyLargo-172.3.1` | `d53ef3af164ee7f3323a46f1db01846e233b0f33` | `68d7bb218f901a84316ca96561a2a1b11e6a6732` | 19 |
| AppleMPIC | `AppleMPIC-1.5.3` | `2bb5e8d7c30f9a7bc078df493eaa99c992c06a38` | `370a2e9ce18a1cc30458ea1120166a42e65e79b6` | 4 |
| AppleVIA | `AppleVIA-151.0.1` | `3f60d1b889a22b3facf623975b5eab22bc2f3139` | `606d2da2eb6b9d61e64a7b474c374ca3effba682` | 5 |

All six imported subtrees have been verified byte-for-byte and mode-for-mode against the listed upstream Apple Git trees.

## Why these form one donor layer

This is a bounded platform-foundation group rather than a bulk historical import.

`AppleMacRISC2PE` contains the MacRISC2 platform expert, CPU/power-management integration, Uni-N handling and platform-function machinery. Its CPU path waits for `KeyLargo` and `AppleMPICInterruptController`, invokes KeyLargo and MPIC platform functions, and consumes IOKit PCI interfaces. Its platform/power trees also name KeyLargo and USBKeyLargo providers.

`AppleMacRISC4PE` provides the corresponding late-G4/G5 platform expert and CPU path. It likewise waits for KeyLargo, contains U3/K2 and MPIC handling, and contains explicit host-MPIC logic for PowerMac/RackMac hardware.

`AppleMacRiscPCI` supplies the PowerPC PCI/DART platform implementation consumed beneath those platform experts. `AppleKeyLargo` provides KeyLargo/K2/USBKeyLargo services, `AppleMPIC` the PowerPC interrupt controller, and `AppleVIA` the VIA platform device support.

The relationships above are present in the donor source itself; they are not inferred solely from project names.

## Promotion state and scope boundary

`AppleMPIC-1.5.3` is materialized unchanged at `src/powerpc/AppleMPIC-1.5.3/` after direct reconciliation with Snow Leopard XNU's `IOInterruptController`, `IOPlatformExpert`, `AppleMacIODevice` and PowerPC interrupt contracts. Its immutable Leopard donor remains the comparison baseline; see `docs/provenance/AppleMPIC-1.5.3-snow-source.md`.

`AppleMacRISC2PE-187.0.5` is now accepted as MacRISC2 platform/CPU and monitor working source in addition to its previously accepted embedded `IOPlatformFunction` target. Every implementation/header blob remains donor-identical. The project-only delta adds `VALID_ARCHS = ppc` to Development/Deployment/Default for the four platform-monitor KEXTs; the main AppleMacRISC2PE KEXT already carried PPC-only policy. `PFParse` is now separately source/API-accepted as the donor-identical host-side platform-function parser utility. Its three configurations deliberately remain host-native with no `ARCHS`/`VALID_ARCHS` pin, while `tools/native-applemacrisc2pe-pfparse-ppc-build.sh` explicitly requests a thin PPC Snow build for later native qualification. MacRISC2CPU's dynamic ApplePMU calls remain a runtime-provider boundary. See `docs/provenance/AppleMacRISC2PE-187.0.5-ioplatformfunction-snow-source.md`, `docs/provenance/AppleMacRISC2PE-187.0.5-platform-monitors-snow-source.md`, and `docs/provenance/AppleMacRISC2PE-187.0.5-pfparse-host-tool.md`.

`AppleKeyLargo-172.3.1` is now also materialized unchanged at `src/powerpc/AppleKeyLargo-172.3.1/` after its four PPC-only targets were reconciled with Snow Leopard AppleMacIO/AppleMacIODevice, IOPCI, DBDMA, power-management and platform-function contracts. Its required `com.apple.driver.IOPlatformFunction` implementation is now active through the exact MacRISC2 project source. See `docs/provenance/AppleKeyLargo-172.3.1-snow-source.md`.

`AppleVIA-151.0.1` is now also materialized unchanged at `src/powerpc/AppleVIA-151.0.1/` after its PPC-only VIA/PMU/CUDA source and embedded interrupt-controller API were reconciled with Snow Leopard `AppleMacIODevice`, `IOService` and `IOInterruptController` contracts. See `docs/provenance/AppleVIA-151.0.1-snow-source.md`.

`AppleMacRiscPCI-3.4` is now also materialized unchanged at `src/powerpc/AppleMacRiscPCI-3.4/` after its PPC-only PCI/HT/PCIe/AGP bridge interfaces and AppleDART `IOMapper` contract were reconciled with Snow Leopard `IOPCIFamily-144` and XNU. Its direct `pmap_find_phys` dependency remains exported by Snow's System6.0 kernel export set. See `docs/provenance/AppleMacRiscPCI-3.4-snow-source.md`.

`AppleMacRISC4PE-204.0.9` is separately accepted after Snow XNU/IOPCI/IOPlatformFunction review with a project-only PPC build-policy correction; its implementation remains donor-identical. Its ApplePMU/IOPMU sleep and processor-speed runtime paths remain provider-gated. See `docs/provenance/AppleMacRISC4PE-204.0.9-ppc-promotion.md`.

No compilation, KEXT linking/loading, platform-function execution, interrupt manipulation, platform mutation or hardware validation is performed on PowerPC-Darwin.org.
