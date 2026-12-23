# Darwin 9–10 source selection policy

**Primary target:** PowerPC Leopard 10.5.x and Snow Leopard 10.6.x, including the community 10.6.8/A5 restoration. Never treat the existence of Apple OSS source as proof of a bootable community image.

## Release-bound source trees

| Target | Full tracked snapshot | Apple OSS tag | Commit |
| --- | --- | --- | --- |
| 10.5.x (Darwin 9) | `src/releases/10.5/xnu-1228.15.4/` | `xnu-1228.15.4` | `083332250d12f1d698a5c3282a18fee46847ec92` |
| 10.5.x | `src/releases/10.5/Libc-498.1.7/` | `Libc-498.1.7` | `7198b93dbba0617e5927ff5a5e783f0e54ff957b` |
| 10.6.x (Darwin 10) | `src/releases/10.6/xnu-1456.1.26/` | `xnu-1456.1.26` | `3ca3bd5593ac4736fb236ffd68a7ccb91ee6c0f0` |
| 10.6.x | `src/releases/10.6/Libc-594.9.1/` | `Libc-594.9.1` | `f7af6c31cc3078243c2d2e320e6af30e2de9813d` |
| 10.6.8-era kernel candidate | `src/releases/10.6.8/xnu-1504.15.3/` | `xnu-1504.15.3` | `99c11f3f90a18f35d3692ea77444b51fd972a4f4` |

The pinned `src/apple-darwin-10.6.8/` source superproject contains **353 Apple OSS gitlinks**, with root `.gitmodules` mappings restored for selective component checkout. These references are not all downloaded source bytes, and exact 10.6.8/A5 image membership remains unproven. The separately maintained `historical/SOURCE_LOCK.json` indexes **additional upstream components** as pinned gitlinks, including Libsystem, cctools, dyld, ld64, XNU and a different 10.6 Libc patch version. Those gitlinks are not full source snapshots. Preserve their exact revisions and reconcile candidate release membership with the real target build before promotion.

## Post-10.7 retention rule

Source after 10.7 is eligible **only** where a concrete component or isolated change is demonstrated architecture-neutral, or explicitly PPC/PPC64 compatible and relevant to Darwin 9/10. The proof must name the upstream commit, affected paths, target compiler/ABI, PPC architecture assumptions, dependencies and a bounded build or source-level verification. Otherwise exclude it from the project tree. Modern monolithic XNU and the macOS 11 Apple OSS distribution superproject are **not retained** in this branch; their upstream GitHub repositories remain available externally.

`toolchains/darwin-xtools/` is retained as a **separate modified PPC/PPC64-capable candidate**, not a drop-in 10.5/10.6 toolchain. Its README explicitly documents PPC/PPC64 support. Validate against era-specific cctools/ld64 before adoption.

## Source discipline

Keep pristine Apple release snapshots unchanged. Put porting patches in reviewable, separately attributed paths; do not overwrite an upstream tree in place. Preserve Apple and third-party license notices. A release-specific source candidate is distinct from community patch output, installed image contents, and actual PPC hardware runtime validation.

For the current build, establish source revision, compiler/linker, OS build, image digest, hardware model and boot ROM, then execute the [first diagnostic](FIRST_CURRENT_DIAGNOSTIC.md) and publish only evidence-backed gate transitions.

## Source parity recovered from project chronology

The project chronology records first-party source builds of **cups-218** (printing) and **libxml2-21** (XML runtime) on the modified 10A190_PPC line. Their complete official Apple OSS source trees are now imported at `src/releases/10.6/cups-218/` and `src/releases/10.6/libxml2-21/`, from exact upstream commits `254894616d00a03a51a36e2873c2928be4d050ed` and `1727d2fb2f5fad56a3dad1f1244143a23958f19b`. These are source-parity recoveries, not a reproduction of the historical binaries. Original contributor credit and source-built runtime evidence remain separate.

Other project-era components such as BootX, 10.6PPC KEXT donors, `OSInstall_10A190.mpkg`, `notifyd`, ImageIO and the A5 file-sharing/ALF remediation require distinct licensing, binary/source and version reconciliation before inclusion. Do not publish proprietary binaries or assume upstream OSS is equivalent to the modified runtime payload.

## Official release membership and toolchain parity

The `source-releases/` directory contains Apple's first-party `release.json` records for **all 10.5.1–10.5.8 and 10.6.0–10.6.8**. `python3 tools/verify_release_parity.py` compares these 17 manifests against pinned historical candidates. Candidate source tags that are not a member of the relevant first-party release must remain separately labelled; the 10.6.8 published toolchain is **cctools-750 and ld64-95.2.12**, not cctools-773/ld64-97.17. The exact 10.6.8 `Libc-594.9.5`, `cctools-750`, and `ld64-95.2.12` source trees are now fully vendored under `src/releases/10.6.8/`. This is a reproducible source baseline, not proof of a PPC-built runtime.

## Snow PowerPC System6.0 compatibility symbol set

The active PowerPC XNU restores `SUPPORT_SYSTEM60_KEXT = 1` for
`ARCH_CONFIG=PPC`. Leopard built the `System6.0` compatibility symbol set
without an architecture exclusion; Snow retained `System6.0.ppc.exports` and
its PPC compatibility symbols but introduced an i386/ARM-only build gate after
dropping PPC from Apple's supported Snow build.

This is a bounded PowerPC reconstruction change in
`src/powerpc/xnu-1504.15.3/config/Makefile`; all official release snapshots
remain unchanged. The retained export set is required by already accepted
PowerPC base-system sources, including AppleCuda's
`com.apple.kernel.6.0` dependency and AppleMacRiscPCI's direct
`pmap_find_phys` use, and it also supplies the legacy platform-expert symbols
consumed by the isolated ApplePMU reconstruction.

See
`docs/provenance/xnu-1504.15.3-system60-ppc-restore.md` and
`patches/xnu-1504.15.3-system60-ppc-restore.patch`. This is source/build-policy
restoration only; successful symbol-set generation, kernel/KEXT linkage and
runtime behavior remain build/hardware validation boundaries.

## XNU regression-comparison checkpoints

Additional complete official XNU snapshots are available at `src/releases/10.6.2/xnu-1486.2.11/` and `src/releases/10.6.3/xnu-1504.3.12/`. These permit direct, release-specific source comparison of the early Snow Leopard XNU transition before the 10.6.8 A5-associated baseline. A source delta alone is not evidence of PPC runtime regression or a justified reversion.

## CMD646 ATA donor source recovery

The exact public Apple source for the CMD646 root/controller chain is now recovered with release parity preserved: `drvAppleCMD646Root-104.2.2` is stored under its verified Apple 10.5.1 membership at `src/releases/10.5.1/`, while `CMD646ATA-107.3.1` is stored separately at `historical/10.5/CMD646ATA/` because no first-party release manifest contains that controller tag.

The public tags are not contemporaneous: the root source is a 2007 Leopard update while Apple's final public CMD646ATA tag is from 2005. That version skew is recorded rather than hidden. The dependency edge is explicit in source: CMD646Root publishes `CMD646Device` nubs, and CMD646ATA includes the root header, matches `CMD646Device`, declares the root KEXT, and subclasses `IOPCIATA`.

Historical donor status is superseded by the accepted working-source review. `drvAppleCMD646Root-104.2.2` and `CMD646ATA-107.3.1` are materialized unchanged under `src/powerpc/`; the root/controller interface and Snow IOATA/IOPCI contracts are source/API-accepted while the public version skew remains explicit. See `docs/provenance/CMD646-ATA-snow-source.md` and `docs/provenance/leopard-cmd646-ata-donors.md`.

## Legacy PCI Ethernet donor source recovery

The exact 10.5.8 source trees for `Apple3Com3C90x-10` and `AppleIntel8255x-19` are now vendored immutably under `src/releases/10.5.8/`.

This is a bounded legacy PCI networking layer. Both drivers subclass `IOEthernetController`, consume `IOPCIDevice`, install through IONetworkingFamily and declare IONetworkingFamily/IOPCIFamily dependencies. Their source covers the PCI, DMA, EEPROM, PHY/media and power-management paths for 3Com 3C90x and Intel 8255x hardware.

Historical donor status is superseded by the accepted Snow working-source review. `Apple3Com3C90x-10` and `AppleIntel8255x-19` are active PPC32 working sources with donor-identical implementation and scoped project metadata after IONetworkingFamily/IOPCIFamily, DMA/address-width, matching, endian and power-management review. See `docs/provenance/legacy-pci-ethernet-snow-source.md` and `docs/provenance/leopard-legacy-pci-ethernet-donors.md`.

## PowerPC Symbios 8xx SCSI source recovery

The exact 10.5.8 `AppleSym8xx-122.3.1` source remains immutable under `src/releases/10.5.8/`, and a reviewed Snow-family PPC32 port is materialized under `src/powerpc/AppleSym8xx-122.3.1/`.

The Leopard controller ABI (`IOSCSIParallelController`, `IOSCSIParallelCommand`, `IOSCSIParallelInterface.h`) was removed before Snow `IOSCSIParallelFamily-211.0.0`; importing the older compatibility family would duplicate the SCSI stack. The active source therefore ports only the controller/task/DMA/lifecycle boundary to Snow `IOSCSIParallelInterfaceController`, while retaining the donor Symbios PCI/register/script engine.

The port uses Snow HBA-private task storage and mapped 32-bit `IODMACommand` segments, enforces all script-visible physical addresses below 4 GiB, caps a script data segment at `0x00ffffff` bytes, preserves the donor one-byte hardware nexus-tag allocation, uses the superclass-owned interrupt source, and delegates CHECK CONDITION autosense to the Snow family. Public Abort/Clear/Reset requests are rejected because Snow 211 corresponding controller `Complete*` callbacks are empty stubs; internal script/bus-reset recovery remains.

Development, Deployment and Default explicitly select `ppc`, and the KEXT now declares the direct `IOSCSIParallelFamily` 2.1.1 dependency alongside IOPCI/IOSCSI/kernel dependencies.

This is source/API/build-policy acceptance only. No compilation, linkage, PCI MMIO, interrupt, DMA, SCSI command, negotiation, reset or hardware validation is claimed. See `docs/provenance/AppleSym8xx-122.3.1-ppc-donor.md` and `docs/provenance/AppleSym8xx-122.3.1-snow-source.md`.

## PowerPC PC Card / ATA working source

The exact 10.5.8 source trees for `IOPCCardFamily-48`, `ApplePCCard16ATA-113` and `ApplePCCardATA-103.3.2` remain pinned immutably under `src/releases/10.5.8/`, with reviewed PowerPC working trees under `src/powerpc/`.

The accepted storage path is `IOPCCardFamilyKext → IOPCCard16Device/IOPCCard16Enabler → ApplePCCard16ATA → ApplePCCardATA → IOATAFamily-251.0.1`. Its implementation source remains donor-identical; project metadata constrains the accepted runtime configurations to PPC32.

The optional `ApplePMUPCCardEject` target is now also source/API/build-policy accepted after direct reconciliation with Snow IOPCIDevice/IOService, the active IOPCCard eject-controller superclass, and the reconstructed ApplePMU client ABI. Its Development/Deployment/Default configurations explicitly select and validate `ppc`. The family aggregate still does not depend on the eject target.

ApplePMU provider attachment, PMU interrupt delivery/timeouts, physical ejection, CardBus resource programming, ATA I/O and hardware compatibility remain native/runtime validation boundaries. See `docs/provenance/PCCard-ATA-snow-source.md`, `docs/provenance/IOPCCardFamily-48-pmu-eject-snow-source.md` and `docs/provenance/leopard-pccard-ata-donors.md`.

## PowerPC SCC and RS-232 serial donor source recovery

The exact 10.5.8 source trees for `AppleRS232Serial-130.2.7` and `AppleSCCSerial-132.4.2` are now vendored immutably under `src/releases/10.5.8/`.

This is a bounded PowerPC serial hardware layer. Both drivers install as IOSerialFamily plug-ins, consume `AppleMacIODevice`, use PowerPC DBDMA, and expose RS-232/SCC serial streams. AppleSCCSerial explicitly identifies its implementation as Mac OS X IOKit PPC code; AppleRS232Serial additionally contains modem power/reset and power-management paths.

Historical donor status is superseded by the accepted Snow working-source review. `AppleRS232Serial-130.2.7` and `AppleSCCSerial-132.4.2` are active PPC32 working sources after IOSerialFamily/AppleMacIO/DBDMA, matching and power-management review. See `docs/provenance/PowerPC-serial-snow-source.md` and `docs/provenance/leopard-ppc-serial-donors.md`.

## PowerPC MediaBay working source

`AppleMediaBay-102.3.1` is now promoted into `src/powerpc/` after review
against active Snow Leopard AppleMacIO/AppleMacIODevice, IOService power
management, IOATA media-bay event constants and the active KeyLargo
`powerMediaBay` platform function.

All implementation source remains byte-identical to the immutable 10.5.8 donor.
Only the Xcode target metadata changes: Development, Deployment and Default now
explicitly set `ARCHS = ppc` and `VALID_ARCHS = ppc`.

See `docs/provenance/AppleMediaBay-102.3.1-snow-source.md` and
`patches/AppleMediaBay-102.3.1-ppc-arch.patch`.

## PowerPC MediaBay donor source recovery

The exact 10.5.8 source tree for `AppleMediaBay-102.3.1` is now vendored immutably under `src/releases/10.5.8/`.

This is a bounded MacIO/ATA platform donor. The controller matches KeyLargo/Heathrow/OHare media-bay hardware, uses the KeyLargo/MacIO platform layer, and coordinates an `AppleMediaBayATANub` that subclasses `AppleMacIODevice` and exposes ATA devices underneath the device-tree media-bay.

Historical donor status is superseded by the accepted Snow working-source review. `AppleMediaBay-102.3.1` is active under `src/powerpc/` after AppleMacIO/IOATA/platform-function, matching and power-management review. See `docs/provenance/AppleMediaBay-102.3.1-snow-source.md` and `docs/provenance/AppleMediaBay-102.3.1-ppc-donor.md`.

## PowerPC NVRAM working sources

`AppleCore99NVRAM-111.3.1` and `AppleFlashNVRAM-105.4.0` are now
materialized unchanged under `src/powerpc/` after Snow Leopard
`IONVRAMController`, platform-registration and device-memory API review.

Both active trees are byte/mode-identical to their immutable 10.5.8 donors.
Core99 explicitly validates PPC across its target configurations; the older
FlashNVRAM project sets `VALID_ARCHS = ppc` on its KEXT target. Both are
root-required.

The sources represent alternative PowerPC BootROM/NVRAM hardware
implementations. Promotion establishes editable working source and API
continuity; it does not establish attachment priority, flash safety or hardware
acceptance.

See `docs/provenance/PowerPC-NVRAM-snow-source.md`.

## PowerPC NVRAM donor source recovery

The exact 10.5.8 source trees for `AppleCore99NVRAM-111.3.1` and `AppleFlashNVRAM-105.4.0` are now vendored immutably under `src/releases/10.5.8/`.

This is a bounded boot/platform-state layer. Both projects subclass `IONVRAMController`, map flash-backed BootROM NVRAM storage, maintain shadow copies and alternating NVRAM regions, and expose read/write/sync operations. AppleFlashNVRAM additionally contains Micron/Sharp and AMD flash implementations.

Historical donor status is superseded by the accepted Snow working-source review. `AppleCore99NVRAM-111.3.1` and `AppleFlashNVRAM-105.4.0` are active unchanged under `src/powerpc/` after IONVRAMController/XNU/IOKit and platform-matching review. See `docs/provenance/PowerPC-NVRAM-snow-source.md` and `docs/provenance/leopard-ppc-nvram-donors.md`.

## PowerPC Heathrow platform dependency source recovery

The last public AppleHeathrow source, `AppleHeathrow-122.0.3` (Apple commit `0b31bd35d3e94029d7fc0d6fbf21ac1859c22e18`, exact tree `0e659c956a8461d098f0b1ae31e5e53757e458f7`), is now materialized unchanged under `src/powerpc/` as a separately published historical PowerPC platform dependency. It is not relabelled as a Mac OS X 10.5.8 or 10.6.8 release member.

The promotion is dependency-driven: active legacy Apple02Audio source calls Heathrow register platform functions that were previously unrepresented in the working source graph. AppleHeathrow provides those exact selectors and remains source-compatible with the reviewed Snow XNU AppleMacIO/IOPlatformExpert/IOInterruptController/DBDMA contracts for PPC32. See `docs/provenance/AppleHeathrow-122.0.3-snow-source.md`.

## PowerPC onboard-audio and I2S donor source recovery

The exact 10.5.8 source trees for `AppleI2S-101.3.1` and `AppleOnboardAudio-258.3.1` are now vendored immutably under `src/releases/10.5.8/`.

This is a bounded machine-audio donor layer. AppleI2S publishes the KeyLargo/K2 I²S platform-function register service. AppleOnboardAudio supplies IOAudioFamily plug-ins/KEXTs, DBDMA engines, I²S transports, GPIO platform interfaces and IOI2C codec paths that explicitly consume the recovered KeyLargo/K2, GPIO and I²C platform layers.

`AppleI2S-101.3.1` is materialized unchanged at `src/powerpc/AppleI2S-101.3.1/` after direct review of Snow Leopard `IOService`, `AppleMacIODevice`, device-tree and platform-function contracts. `AppleOnboardAudio-258.3.1` is materialized with target-specific acceptance: DBDMA engines, legacy codecs/helpers, AOAHALPlugin, the legacy `Apple02Audio` PPC32 provider, the source-complete modern-provider `AppleTAS3004Audio`/`AppleTopazAudio` plug-ins, and the modern `AppleOnboardAudio` provider implementation/build policy are accepted only after their individual source/API/dependency reviews. The provider's core runtime contracts are represented by AppleDBDMAAudio, IOAudioFamily, IOUSBFamily, Snow XNU, KeyLargo/K2, AppleI2S, AppleI2C/PPCI2C and IOI2CFamily, with mapped register access retaining explicit little-endian conversion. The published `AppleOnyxAudio`/`AppleToonieAudio` targets remain include-only stubs and are not active source. Non-active reconstruction candidates are now tracked separately: a pinned MIT/BSD PowerDarwin D94 `OpenOnyx` replacement for the Onyx/PCM3052 contract and an independently authored Toonie Apple-ABI candidate constrained to pinned Linux v2.6.32 behavioral evidence. The codeless `AppleIOI2CAudioCodec` personality remains metadata-only. These candidates do not enter the active source or aggregate package until their native PowerPC compile/link and promotion gates are satisfied, so full aggregate package/runtime hardware coverage remains outside acceptance. Apple02Audio's older-machine power/mux path is now closed by the separately published `AppleHeathrow-122.0.3` provider, while AOAHAL/CoreAudio remains an explicit Snow SDK boundary. Its legacy `PPCI2CInterface` paths are no longer classified as obsolete: the companion AppleI2C provider is now restored because Snow IOGraphics/AppleHWSensor/IOI2C source still consumes that interface. See `docs/provenance/leopard-ppc-onboard-audio-donors.md`, `docs/provenance/AppleI2S-101.3.1-snow-source.md` and `docs/provenance/AppleI2C-400.0.3-snow-source.md`.

## PowerPC GMAC Ethernet donor source recovery

The exact 10.5.8 source tree for `AppleGMACEthernet-159.3.1` is now vendored immutably under `src/releases/10.5.8/`.

This is a bounded built-in PowerMac Ethernet donor. The driver installs as an `IONetworkingFamily.kext` plug-in, declares IONetworkingFamily/IOPCIFamily dependencies, matches Uni-N/K2 GMAC hardware, and uses the recovered KeyLargo platform service for PHY reset. Its source therefore joins the already recovered MacRISC/KeyLargo platform layer rather than a generic networking sample.

The exact donor tree is now also materialized unchanged at `src/powerpc/AppleGMACEthernet-159.3.1/` after source-level reconciliation with Snow Leopard `IONetworkingFamily-65.2.1` and `IOPCIFamily-144`. This is a reviewed working-source promotion, not a claim of successful KEXT build or hardware operation. The immutable donor remains the comparison baseline. See `docs/provenance/AppleGMACEthernet-159.3.1-ppc-donor.md` and `docs/provenance/AppleGMACEthernet-159.3.1-snow-source.md`.

## PowerPC AppleThermal working source

`AppleThermal-101.3.2` is now promoted under `src/powerpc/` after review
against the active AppleI2C/PPCI2CInterface, AppleMacIODevice, device-tree and
Snow IOService power-management contracts.

Its implementation source remains byte-identical to the immutable 10.5.8 donor.
Only the Xcode target metadata changes: Development, Deployment and Default now
explicitly set `ARCHS = ppc` and `VALID_ARCHS = ppc`.

See `docs/provenance/AppleThermal-101.3.2-snow-source.md` and
`patches/AppleThermal-101.3.2-ppc-arch.patch`.

## PowerPC AppleGPIO core working targets

`AppleGPIO-131.0.0` is materialized under `src/powerpc/` with all four KEXT
targets accepted after review against the active IOPlatformFunction,
AppleKeyLargo, AppleI2C, IOI2CFamily and Snow IOService/PM surfaces:
`AppleGPIO`, `MacIOGPIO`, `I2CGPIO`, and `IOI2CDriveBayGPIO`.
Their legacy target build settings explicitly add `VALID_ARCHS = ppc`;
implementation source remains donor-identical.

The DriveBay MGPIO source does contain an ApplePMU fallback, but that block is
disabled in Apple's published source. Its compiled interrupt path uses the
device-tree `platform-drivebay-sense-<phandle>` IOPlatformFunction resource,
which closes against the accepted platform-function/GPIO machinery. Runtime
device-tree data and interrupt behavior remain hardware-validation boundaries,
not missing source dependencies.

See `docs/provenance/AppleGPIO-131.0.0-core-snow-source.md` and
`patches/AppleGPIO-131.0.0-core-ppc.patch`.

## PowerPC DynamicPowerStep working source

`DynamicPowerStep-1.6.0` is now promoted under `src/powerpc/` after review
against Snow Leopard's configd/SystemConfiguration private plugin headers and
10.6.8 IOKit power-management APIs.

The C implementation remains byte-identical to the immutable 10.5.8 donor and
already returns immediately when `__ppc__` is not defined. The legacy
one-target PBX metadata is made deterministic for this PowerPC reconstruction
with project-level `ARCHS = ppc` and target-level
`VALID_ARCHS = ppc`.

See `docs/provenance/DynamicPowerStep-1.6.0-snow-source.md` and
`patches/DynamicPowerStep-1.6.0-ppc-arch.patch`.

## PowerPC thermal, fan, GPIO and dynamic-power donor source recovery

The exact 10.5.8 source trees for `DynamicPowerStep-1.6.0`, `AppleThermal-101.3.2`, `AppleFan-110.3.1` and `AppleGPIO-131.0.0` are now vendored immutably under `src/releases/10.5.8/`.

This is a bounded PowerPC machine-management layer. AppleThermal and AppleFan consume the recovered PPC I²C interface, AppleGPIO exposes I²C/MacIO GPIO platform-function services, and DynamicPowerStep is explicitly PowerPC-only user-space processor-speed policy.

Historical donor status is superseded by separate accepted Snow working-source reviews: `AppleThermal-101.3.2`, `AppleFan-110.3.1`, `AppleGPIO-131.0.0`, and `DynamicPowerStep-1.6.0` are active after their I²C/platform-function/power-management contracts were reconciled. See `docs/provenance/AppleThermal-101.3.2-snow-source.md`, `docs/provenance/AppleFan-110.3.1-snow-source.md`, `docs/provenance/AppleGPIO-131.0.0-core-snow-source.md`, `docs/provenance/DynamicPowerStep-1.6.0-snow-source.md`, and `docs/provenance/leopard-ppc-thermal-power-donors.md`.

## PowerPC K2 SATA working sources

`AppleK2SATARoot-105.2.2` and `AppleK2SATA-104.3.2` are now
materialized unchanged under `src/powerpc/` after review against the active
Snow Leopard IOPCIFamily, IOATAFamily/IOPCIATA, IOInterruptController and
power-management contracts.

The root attaches to K2 SATA PCI hardware, publishes `AppleK2SATADevice`
nubs and its local interrupt controller; the controller consumes those nubs as
an `IOPCIATA` subclass. Both projects already set `VALID_ARCHS = ppc`
and retain their original PPC/big-endian compiler settings, so no source or
project mutation is introduced.

See `docs/provenance/K2-SATA-snow-source.md`.

## Built-in PowerPC parallel ATA working sources

`AppleKauaiATA-121.3.4` and `KeyLargoATA-111.3.1` are now
materialized unchanged under `src/powerpc/` after review against the active
Snow Leopard MacIOATA/IOATA, AppleMacIODevice, PPC DBDMA, IOPCI and
IOPolledInterface contracts.

Both KEXT projects already constrain the relevant target/configurations to PPC,
so no source or project mutation is introduced. Kauai's optional polled-I/O
adapter uses the same `IOPolledInterface` signatures retained by Snow
Leopard; this establishes source compatibility only, not hibernation
acceptance.

See `docs/provenance/Builtin-Parallel-ATA-snow-source.md`.

## PowerPC Kiwi ATA working sources

`AppleKiwiRoot-105.3.1` and `AppleKiwiATA-102.3.2` are now
materialized unchanged under `src/powerpc/` after Snow Leopard
IOPCI/IOATA/IOInterruptController/IOService platform-function review.

Both legacy targets already set `VALID_ARCHS = ppc`; the root also retains
its big-endian compiler flag. The controller's embedded older
`AppleKiwiRoot.h` differs from the newer root header only by a private
`AppleKiwiIC::myProvider` member relevant to the root implementation. The
controller calls only the unchanged `AppleKiwiRoot::getLock(bool)`
interface, so no source merge or header substitution is introduced.

The named removable-bay platform functions are device-tree/runtime contracts
and remain outside source-only acceptance.

See `docs/provenance/Kiwi-ATA-snow-source.md`.

## PowerPC ATA and SATA boot-storage donor source recovery

The exact 10.5.8 source trees for `AppleK2SATA-104.3.2`, `AppleK2SATARoot-105.2.2`, `AppleKauaiATA-121.3.4`, `KeyLargoATA-111.3.1`, `AppleKiwiATA-102.3.2` and `AppleKiwiRoot-105.3.1` are now vendored immutably under `src/releases/10.5.8/`.

This is a bounded PPC boot-storage layer. K2 SATA and Kiwi have explicit root/controller pairs; Kauai and KeyLargo subclass the retained IOATA controller interfaces. The projects declare IOATA/IOPCI dependencies and boot/root installation roles in their own source metadata.

Historical donor status is superseded by accepted Snow working-source reviews. The K2 SATA pair, built-in Kauai/KeyLargo ATA drivers, and Kiwi root/controller pair are active under `src/powerpc/` after IOATA/IOPCI, matching and source-delta review. See `docs/provenance/K2-SATA-snow-source.md`, `docs/provenance/Builtin-Parallel-ATA-snow-source.md`, `docs/provenance/Kiwi-ATA-snow-source.md`, and `docs/provenance/leopard-ppc-ata-sata-donors.md`.

## Snow Leopard IOI2CFamily source materialization

`IOI2CFamily-111.0.2` is now materialized under `src/powerpc/` as active Snow Leopard source. This is not a Leopard backport: the Darwin 10.6.8 superproject itself pins the exact Apple commit `7e0cc3f7e809668d5ec44d360b6e8974348b7537`, and the active tree is byte/mode-identical to that commit's recovered tree `fd6506dace2f0886ec3e83d994fc3e44bba7e3c8`.

All concrete IOI2CFamily products already declare `VALID_ARCHS = ppc`, so promotion requires no architecture mutation. The active-tree materialization is guarded independently from the preserved comparison/dependency snapshot. See `docs/provenance/IOI2CFamily-111.0.2-snow-source.md`.

## PowerPC ADB and I2C source recovery

The exact 10.5.8 sources for `IOI2CFamily-111.0.2`, `AppleI2C-400.0.3`, `IOADBFamily-6`, `AppleADBKeyboard-239.1`, `AppleADBMouse-212` and `AppleADBButtons-300` remain vendored immutably under `src/releases/10.5.8/`. The separately published historical `AppleCuda-110.0.2` source is additionally pinned from Apple OSS as a PowerPC platform dependency, not relabelled as a 10.5.8/10.6.8 release member.

The ADB device drivers consume `IOADBDevice` and declare `IOADBFamily`. The IOADB donor bundle compiles `IOPMUADBController` and publishes a PMU personality. Historical Apple xnu-1.1 implementation source plus later Apple-client/OpenPMU interface evidence now close the controller’s dynamic consumer contract without promoting a Snow ApplePMU provider. Active `src/powerpc/IOADBFamily-6/` therefore restores the donor-identical `IOPMUADBController` source/header phases and original `AppleMacIODevice`/`adb` personality while retaining the single `VALID_ARCHS = ppc` project delta. Its `sendMiscCommand`, interrupt-registration and deregistration calls are source/API-closed against the isolated non-active ApplePMU reconstruction; provider attachment, interrupt delivery and ADB traffic remain native/runtime gates.

`AppleCuda-110.0.2` supplies an independent open hardware controller for CUDA-era machines. `IOCudaADBController` subclasses the active `IOADBController`; AppleCuda matches active `AppleVIADevice`, and Snow retains its IOService/interrupt/device-memory/user-client/RootDomain PM contracts plus the `com.apple.kernel.6.0` compatibility bundle. Its implementation remains Apple-tag-identical and only its project metadata adds `VALID_ARCHS = ppc`.

`IOI2CFamily-111.0.2` remains active from the exact Darwin 10.6.8 superproject pin, and `AppleI2C-400.0.3` remains active as the companion `PPCI2CInterface` provider required by Snow IOGraphics, AppleHWSensor and IOI2C user code. `AppleADBKeyboard-239.1`, `AppleADBMouse-212`, and `AppleADBButtons-300` are now active PPC32 device KEXTs with donor-identical implementation/header blobs and project-only `VALID_ARCHS = ppc` policy after Snow IOADB/IOHID/IOService/device-tree review. Mouse and Buttons consume the accepted Keyboard service, while all three personalities match active `IOADBDevice`. PMU-named device-tree paths are retained as hardware-layout data. PMU-backed ADB is now source/API/build-policy accepted through `IOPMUADBController`; the Snow-compatible ApplePMU provider remains isolated and non-active pending native PowerPC qualification and explicit promotion.

### ApplePMU provider-closure boundary

ApplePMU is now tracked as a cross-cutting provider dependency rather than only
an ADB/PC Card blocker. Apple's historical xnu-1.1 source supplies the
ApplePMU service, VIA-backed PMU transport, direct misc-command path, RTC/NVRAM/
ADB children and platform-expert RTC/halt hooks. Published Leopard/Snow Apple
clients establish the later provider ABI: service match `ApplePMU`, resource
`IOPMU`, `sendMiscCommand`, PMU interrupt register/deregister,
`sleepNow`, `setSpeedNow`, `cpuReset`, `prepareForSleep` and
`recoverFromSleep`, plus the legacy AutoWake/AutoPower interest-message
surface consumed by the restored PowerManagement PPC path.

Active source consumers include IOI2CFamily's PMU controller, AppleI2C,
IOGraphics, MacRISC4, the accepted MacRISC2CPU source, Snow XNU and
PowerManagement. ApplePMUPCCardEject and the excluded IOADB PMU controller add
retained requirements. The DriveBay GPIO target is not part of this boundary because its
ApplePMU fallback is commented out in Apple's source.

No provider is accepted merely from historical or third-party reconstruction
evidence. A bounded adaptation now lives at
`historical/reconstructions/ApplePMU-snow-adapter/`, deliberately outside
`src/powerpc/`. It may be reviewed and regression-tested as reconstruction
source but cannot become an accepted build input until the remaining
source/build closure is completed and the provider is explicitly promoted with
separate provenance. Non-Apple PowerMac sources are permitted only as pinned
corroboration for protocol/lifecycle details absent from published Apple
provider source; they do not replace Apple source authority. Snow's published
AppleCuda behavior is Apple authority for the PMU cookie, legacy power-
management compatibility contract, distinct AutoWake/AutoPower controller
semantics, and root-domain setting split. The PMU AutoWakeSeconds path is now
bounded to the recovered `0x80` absolute wake timer using the historical PMU
RTC, with `0x82` disabling it. AutoPowerSeconds is now independently bounded
to Apple's NewWorld PMU `0x8E` startup protocol: selector `0x00` programs
the four-byte absolute startup time and selector `0x02` disables it. The later Apple
XNU component split is also authoritative for reconstruction: PMU-backed ADB
remains a separate open consumer, the historical PMU NVRAM child is excluded,
and provider-side RTC/power-controller/power-source behavior must be closed
before build promotion. The non-active candidate now closes that controller
lifecycle at source level using Snow's own platform-expert, IOService,
IOPMPowerSourceList, IOPMPowerSource and root-domain APIs; OpenPMU remains
corroborating behavior only. It now also carries an explicit ppc-only
ApplePMU KEXT target and the pinned ApplePMU/AppleVIADevice/pmu personality,
while remaining outside `src/powerpc/` and outside canonical build inputs.
The provider-side protocol surface is now source-closed at reconstruction
level, including distinct wake and scheduled-startup timers. The remaining
build boundary is PowerPC compile/link validation of the isolated target. See
`docs/provenance/ApplePMU-historical-donor-recovery.md`,
`docs/provenance/ApplePMU-snow-client-contract.md`,
`docs/provenance/ApplePMU-later-provider-layout.md`,
`docs/provenance/ApplePMU-snow-adapter-candidate.md`,
`docs/provenance/ApplePMU-snow-power-source-candidate.md`,
`docs/provenance/ApplePMU-snow-power-controller-candidate.md`,
`docs/provenance/ApplePMU-snow-build-target-candidate.md`,
`docs/provenance/ApplePMU-newworld-startup-timer-evidence.md`, and
`docs/provenance/ApplePMU-snow-userclient-compat-candidate.md`.

These are source/API/build-policy states, not claims of built or loaded KEXTs. See `docs/provenance/leopard-ppc-adb-i2c-donors.md`, `docs/provenance/IOADBFamily-6-core-snow-source.md`, `docs/provenance/IOADBFamily-6-pmu-adb-snow-source.md`, `docs/provenance/AppleCuda-110.0.2-snow-source.md`, `docs/provenance/adb-input-devices-snow-source.md`, `docs/provenance/IOI2CFamily-111.0.2-snow-source.md` and `docs/provenance/AppleI2C-400.0.3-snow-source.md`.

## PowerPC MacRISC4 platform-expert working source

`AppleMacRISC4PE-204.0.9` is now promoted into `src/powerpc/` after Snow Leopard XNU/IOPCI/IOPlatformFunction review.

The implementation source remains byte-identical to the immutable 10.5.8 donor. The only active-tree mutation is the Xcode project build policy: Development, Deployment and Default now each explicitly set `ARCHS = ppc` and `VALID_ARCHS = ppc`. This removes host/default architecture ambiguity while preserving the donor's big-endian and PPC compiler settings.

The source depends on the already active MacRISC2 IOPlatformFunction implementation, AppleMPIC, AppleKeyLargo/K2, AppleMacRiscPCI, AppleVIA, IOI2CFamily and AppleI2C sources. Its reviewed ApplePlatformExpert, IOCPU, IOPM, PPC machine-routine and IOPCIFamily interfaces remain present in the active Snow Leopard source.

See `docs/provenance/AppleMacRISC4PE-204.0.9-ppc-promotion.md` and `patches/AppleMacRISC4PE-204.0.9-ppc-arch.patch`.

## PowerPC platform-foundation donor source recovery

Six official Mac OS X 10.5.8 PPC platform sources are now vendored immutably under `src/releases/10.5.8/`: `AppleMacRISC2PE-187.0.5`, `AppleMacRISC4PE-204.0.9`, `AppleMacRiscPCI-3.4`, `AppleKeyLargo-172.3.1`, `AppleMPIC-1.5.3` and `AppleVIA-151.0.1`.

They are treated as one bounded donor layer because the platform-expert source itself exposes the dependency edges: MacRISC2 and MacRISC4 CPU/platform paths consume KeyLargo, MPIC and PCI services, while the companion projects provide those machine-level facilities. Each imported subtree is pinned to its exact Apple Git tree in `tools/verify_source_graph.py`.

`AppleMPIC-1.5.3` is materialized unchanged at `src/powerpc/AppleMPIC-1.5.3/` after direct Snow Leopard XNU interrupt-controller/platform-expert API review. `AppleMacRISC2PE-187.0.5` is now accepted at source/API/build-policy level for its main platform/CPU KEXT and four bundled platform-monitor KEXTs: all implementation/header blobs remain donor-identical, the main target already validates PPC, and the only active-tree mutation adds `VALID_ARCHS = ppc` to Development/Deployment/Default for the four monitor targets. The same Apple project’s `PFParse` host utility is separately source/API-accepted without changing its project architecture policy: `-DPFPARSE` selects the user-space parser path, the target remains host-native, and the native PowerPC gate supplies `ARCHS=ppc`/`VALID_ARCHS=ppc` externally for later qualification. `MacRISC2CPU` resolves `ApplePMU` dynamically as an `IOService`, so PMU-dependent sleep/speed/reset behavior remains a separate runtime-provider gate rather than a compile/link dependency. `AppleKeyLargo-172.3.1` is materialized unchanged after review of its four PPC-only KeyLargo/K2 targets against Snow AppleMacIO/AppleMacIODevice, IOPCI, DBDMA, power-management and the restored IOPlatformFunction dependency. `AppleVIA-151.0.1` is materialized unchanged after direct Snow XNU review of its PPC-only AppleMacIODevice/IOService/IOInterruptController path. `AppleMacRiscPCI-3.4` is also materialized unchanged after review of its PPC-only PCI/HT/PCIe/AGP bridge API and AppleDART `IOMapper`/kernel-export dependencies against Snow `IOPCIFamily-144` and XNU. `AppleMacRISC4PE-204.0.9` is separately accepted with its project-only PPC build-policy correction. These active-tree states are source/dependency promotions, not claims of successful KEXT builds or hardware operation. See `docs/provenance/leopard-ppc-platform-foundation-donors.md`, `docs/provenance/AppleMPIC-1.5.3-snow-source.md`, `docs/provenance/AppleMacRISC2PE-187.0.5-ioplatformfunction-snow-source.md`, `docs/provenance/AppleMacRISC2PE-187.0.5-platform-monitors-snow-source.md`, `docs/provenance/AppleMacRISC2PE-187.0.5-pfparse-host-tool.md`, `docs/provenance/AppleMacRISC4PE-204.0.9-ppc-promotion.md`, `docs/provenance/AppleKeyLargo-172.3.1-snow-source.md`, `docs/provenance/AppleVIA-151.0.1-snow-source.md` and `docs/provenance/AppleMacRiscPCI-3.4-snow-source.md`.

## PowerPC bootloader donor source recovery

The last Leopard release member `BootX-81` is now vendored at `src/releases/10.5.8/BootX-81/` from Apple OSS commit `814114e6a6cf10dfa512c520f5a1c1fb9c58a432`, exact tree `bbdabe9d297a565705316039581861f438791389`. BootX is absent from Apple's 10.6.x OSS manifests, so it remains explicitly classified as a Leopard PowerPC boot donor.

This donor has a direct restoration role rather than merely chronological interest: its build contract is `INCLUDED_ARCHS=ppc` and its install rules produce `/usr/standalone/ppc/bootx.bootinfo` and `bootx.xcoff`. The donor remains immutable and is not relabelled as Snow source. A reviewed working copy is now admitted under `src/powerpc/BootX-81/` after reconciling Snow XNU boot-args revision 2, Snow MKext2 startup-cache transport, Snow `bless` bootinfo handling, and the active `kext_tools-180.2.1` OF/PPC cache policy. Acceptance is PPC32/Open Firmware source continuity only, not build or boot validation. See `docs/provenance/BootX-81-ppc-boot-donor.md` and `docs/provenance/BootX-81-snow-source.md`.

## Objective-C GC dependency source recovery

The earlier Apple OSS `libauto-141` snapshot remains pinned at
`src/releases/10.6/libauto-141/`, exact tree
`af6613690cde12aba7da82927ba2c694045f5339`, as historical Snow evidence.

The active dependency is now Apple's exact archived `libauto-141.2` source.
The recovered Apple tarball has SHA-256
`8b2be345f1959fb79bacca16a7907d53eaa2bdb9ff0563bf9bbdcdc16ef067fb`;
its pristine 115-file Git tree is
`67b88e8ab6dbdf598a68347e6c7d43d46f1aa3f8` and is retained under
`historical/donors/libauto-141.2/`. This exact later-Snow source materially
differs from 141 and therefore supersedes the interim active 141 tree rather
than coexisting as a competing implementation.

The exact 141.2 Xcode project preserves a demonstrated PowerPC build-policy
defect: Snow's `LibSystem` aggregate depends on the new `libauto.a` target
plus the compatibility dylib, while the relevant architecture lists omit part
or all of the implementation's retained PowerPC support. The source contains
explicit PPC32 and PPC64 arena, atomic, thread-state and stack paths, and the
pinned Apple `autozone-77.1` predecessor explicitly shipped `ppc64` in its
Deployment architecture policy.

The active `src/powerpc/libauto-141.2/` tree now restores both `ppc` and
`ppc64` across the four lists that govern the Snow LibSystem products:
PBXProject Debug/Release and `libauto.a` Debug/Release. The compatibility
shim has no target-local `ARCHS` and therefore inherits the project-level
PowerPC64 policy. The cumulative active tree is
`75246298197b90146f0e93db3bcc01c71b6f0e5d`; all implementation sources
remain byte-identical to the exact donor.

The verified consumer `DSTools-134/DSObjCWrappers.framework` remains the
concrete Objective-C GC dependency. Source/build-policy acceptance now covers
PPC32 and PPC64, but does not imply successful native build, LibSystem
integration, Objective-C GC runtime behavior or G5 validation; see
`docs/provenance/libauto-141.2-objc-gc-dependency.md` and
`docs/provenance/libauto-141.2-ppc64-source.md`.

## Notification-service source uplift

The recovered 10A222 project evidence identifies the later Snow Leopard `notify-23` source rebuild as an important PPC-compatible successor-contract intervention when the older 10A190 notifier was insufficient. Exact Apple OSS sources now coexist for `notify-16` (10.5.8), `notify-23` (10.6.0), and `notify-25.1` (10.6.8) under their release-specific directories. The three source versions are suitable for contract and regression comparison. This does not recover Educovas' original compiled notifier, patches or boot logs, nor independently validate PPC runtime behaviour.

### Verified notify successor source delta

`docs/notify_23_to_25_1_source_delta.json` records four changed paths and review findings. The 10.6.8 daemon changes `_notify_lib_notify_state_new(0)` to `_notify_lib_notify_state_new(0, 1024)`, a concrete successor library-contract difference; the MIG definition also moves to the SDK. This makes unqualified reversion to the earlier daemon unsafe as an automatic operation. Reconcile Libnotify and SDK-generated IPC interfaces before PPC build/boot acceptance.

### Candidate-vs-release distinction

The vendored `src/releases/10.6/Libc-594.9.1` is a retained historical source candidate, **not** the first-party Mac OS X 10.6.0 Libc release member (`Libc-583`). The first-party 10.6.8 Libc member is `Libc-594.9.5`. The release-parity verifier explicitly labels this exception instead of silently promoting it to shipping provenance.


### AppleUSBAudio DarwinBuild donor classification

`AppleUSBAudio-273.4.1` is treated as an additional Snow dependency/donor,
not as a member of Apple's separate 10.6.8 OSS source manifest. DarwinBuild
10.6.4 explicitly selects 273.4.1 and the 10.6.5–10.6.8 build descriptions
inherit it without override. The pinned APSL source is promoted unchanged
because its KEXT, static float-library and project configurations already
select `ppc`, while the Snow IOAudioFamily/IOUSBFamily dependency contract
remains represented in the active tree.

This classification does not infer an `AppleiSubEngine` implementation:
273.4.1 contains none. The separate iSub service is now explicitly classified as
an optional unavailable/proprietary runtime-provider boundary, not a missing
base-system source dependency. AppleOnboardAudio's DBDMA consumer discovers it
dynamically and continues without it. Any future independently licensed iSub
implementation is a separate assessment/promotion path. Native PowerPC
compile/link evidence is required before AppleUSBAudio build acceptance, and
runtime USB/audio validation remains a later hardware gate.

## Snow autofs dependency boundary

The accepted `autofs-154` PowerPC working source retains its existing scoped
project-level architecture restoration. Its direct PBX framework link set is now
classified explicitly: CoreFoundation, DirectoryService and
SystemConfiguration have represented Snow source producers in `CF-550.43`,
`DirectoryService-621.12` and `configd-293.8`; `NetFS.framework` is a
Snow SDK/runtime closed-framework compile/link interface and is not represented
as an Apple OSS release project.

Apple's 10A432 DarwinBuild record separately retains the wider autofs build,
header, library and static-library dependency inventory. That inventory is not
treated as proof of native compatibility. The next bounded gate is
`tools/native-autofs-154-ppc-build.sh`, also included in the aggregate native
qualification suite. It builds/inspects only and performs no install, KEXT load,
mount, automount mutation, directory/network service transaction or NetFS/NFS
traffic.

See `docs/provenance/autofs-154-source-dependency-boundary.md`.

## Snow Apple16X50Serial core dependency boundary

The accepted `Apple16X50Serial-24` PowerPC core target remains independently
selectable from the separate ACPI plug-in. Its source-facing runtime/provider
contract is closed against canonical Snow sources: `IOPCIFamily-144`
(bundle 2.6.5), `IOSerialFamily-56` (bundle 10.0.3), and
`xnu-1504.15.3`. These satisfy the core KEXT's declared IOPCI >= 2.5,
IOSerial >= 10.0.2 and Darwin 10 KPI boundaries, and the consumed
IOPCIDevice / IOSerialStreamSync interfaces are present.

Apple's project-wide DarwinBuild record still names IOACPIFamily because the
upstream project also contains ACPI targets. That does not reintroduce ACPI as
a dependency of the accepted PowerPC core target after the reviewed target
separation.

The next bounded gate is
`tools/native-apple16x50serial-24-ppc-build.sh`, also included in the
aggregate native PowerPC qualification suite. It builds only the core
`Apple16X50Serial` Deployment target and performs no install, KEXT load, PCI
configuration, serial I/O, power-management action or hardware validation.

See
`docs/provenance/Apple16X50Serial-24-source-dependency-boundary.md`.

## Snow IOATAPI / IOSCSI provider boundary

The accepted `IOATAPIProtocolTransport-251.0.1` PowerPC transport and
`ATAPILogger` architecture repairs remain source-local. Their open-source
dependency paths are now explicit: `IOATAFamily-251.0.1` supplies the ATA
provider contract, `xnu-1504.15.3` supplies Darwin KPI and
`sys/kdebug.h`, and `libutil-21` supplies/export
`reexec_to_match_kernel`.

The KEXT also declares `IOSCSIArchitectureModelFamily` as a runtime provider
and ATAPILogger consumes IOSCSI debugging/timestamp headers through
Kernel.framework private-header search paths. No
`IOSCSIArchitectureModelFamily` project exists in Apple's 10.6.8 OSS release
inventory, so that interface is classified as a closed Snow SDK/runtime
provider boundary rather than fabricated or substituted source.

The next bounded gate is
`tools/native-ioatapi-251.0.1-ppc-build.sh`, included in the aggregate native
PowerPC suite. Building the parent target also builds the dependent logger,
thereby testing private SDK-header and libutil availability without running the
logger or mutating tracing/storage state.

See
`docs/provenance/IOATAPIProtocolTransport-251.0.1-source-dependency-boundary.md`.

## Snow standalone USBTracer dependency boundary

The separately tracked `IOUSBFamily-424.4.1/USBProberV2/USBTracer` project
keeps its existing scoped PPC architecture restoration. Its source-facing
dependencies are now explicit: `IOKit.framework` is represented by
`IOKitUser-514.16.50`; `libutil-21` supplies/export
`reexec_to_match_kernel`; `xnu-1504.15.3` supplies the power-management and
kdebug interfaces; and `IOUSBFamily-424.4.1` itself supplies `USB.h`,
`USBTracepoints.h`, and `IOUSBFamilyInfoPlist.pch`.

The standalone project deliberately uses the Snow System.framework private
header path and private compiler defines. This is treated as an installed
Snow SDK/runtime header surface backed by those represented source interfaces,
not as a reason to fabricate alternate headers.

USBTracer changes kernel trace-buffer and USB debug/sysctl state when executed,
so source qualification must not run the built tool. The next bounded gate,
`tools/native-usbtracer-424.4.1-ppc-build.sh`, builds and inspects a thin PPC
executable only and is included in the aggregate native qualification suite.

See `docs/provenance/USBTracer-standalone-source-dependency-boundary.md`.

## Snow AppleRAID dependency boundary

The accepted `AppleRAID-4.0.6` PPC architecture restoration is now paired
with an explicit source/dependency classification. The KEXT's declared
`IOStorageFamily >= 1.6` contract is satisfied by canonical
`IOStorageFamily-116.1.41` (bundle 1.6.3), with Darwin 10 KPI interfaces from
`xnu-1504.15.3`. The static user library consumes represented
`CF-550.43`, `IOKitUser-514.16.50`, IOStorageFamily and xnu interfaces.

The aggregate Apple target also builds `artest`. That diagnostic tool links
CoreFoundation, IOKit, the project-built `libAppleRAID.a`, and
`MediaKit.framework`. No MediaKit project exists in Apple's 10.6.8 OSS
release inventory, so MediaKit is classified as a closed Snow SDK/runtime
framework boundary for the diagnostic target only; it is not a kernel-driver
dependency and no substitute implementation is fabricated.

The next bounded gate is
`tools/native-appleraid-4.0.6-ppc-build.sh`, included in the aggregate native
PPC qualification suite. It builds the AppleRAID aggregate target and inspects
the KEXT, static user library and `artest` products without loading/executing
them or mutating RAID/LVM/media state.

See `docs/provenance/AppleRAID-4.0.6-source-dependency-boundary.md`.

