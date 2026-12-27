# Tracked PowerPC development sources: 10.6.8

`src/powerpc/` is the **tracked, editable PowerPC working source tree**. It began with all 326 project directories from the exact official 10.6.8 release snapshot, with the initial source-bound architecture patches materialized in their actual Xcode project files. Subsequent reviewed PowerPC commits have modified additional project configurations, source files and build scripts. This is a real Git tree of ordinary files and directories, **not gitlinks or a patch-only catalogue**. Git object sharing avoids duplicating unchanged upstream blobs.

The pristine upstream comparison tree is `src/releases/10.6.8/`. Its Git tree object is `a706ce871183ebfe4b3ea9f9220b65e21475314d`. The development source was created by copying that tree as a Git tree, then applying each `patches/*.patch` independently to its corresponding working file with strict zero-fuzz application. The patch catalogues and source-pinned manifests remain historical provenance, not substitutes for the working files.

**Current measured coverage (27 December 2026 readback, canonical `PowerPC` `d7a7fea3b1ecfbc4d782bf3fd6c69324f19c231e`):** the tree has 374 active component directories: all 326 official 10.6.8 baseline projects plus 48 separately sourced dependency/donor components. Among the 326 baseline projects, 176 active trees differ from pristine and 150 remain byte-identical. The repository contains 79 explicit component-level `*-ppc-source-audit.md` records with 79 matching tests and 404 total provenance documents. Byte identity alone is not acceptance; reviewed-unchanged components require a pinned audit boundary. See [`CURRENT_SOURCE_STATUS.md`](CURRENT_SOURCE_STATUS.md) for the concise current frontier and acceptance-state definitions. The ordered Apple 10.6.8 manifest source-reconciliation sequence is complete through `zsh-53`. PR #479 adds no active-tree delta: it closes the accepted `configd-293.8` desktop dependency/source classification and adds its 23-target PPC32 native gate to the aggregate qualification suite. PR #483 closes the required SpamAssassin-144.2 Perl source-dependency graph against accepted `perl-63` and exact Snow `CPAN-27` without an unnecessary CPAN mutation; PR #484 fixes only the focused dependency regression. The autofs-154 direct framework dependency boundary is now also closed at source level: CoreFoundation, DirectoryService and SystemConfiguration are represented by Snow source producers, while NetFS is explicitly classified as a closed Snow SDK/runtime framework boundary; a bounded native PPC build gate is prepared and added to the aggregate suite. The Apple16X50Serial-24 core source-facing dependency graph is now closed against accepted Snow `IOPCIFamily-144`, `IOSerialFamily-56` and `xnu-1504.15.3`; the separate ACPI target remains intentionally outside the core target dependency, and a bounded native PPC build gate is prepared. The IOATAPIProtocolTransport-251.0.1 open-source dependency path is now closed against accepted Snow `IOATAFamily-251.0.1`, `xnu-1504.15.3` and `libutil-21`; the required IOSCSI architecture-model interface is explicitly classified as a closed Snow SDK/runtime provider boundary, and a parent-target PPC gate is prepared to exercise both the KEXT and ATAPILogger build paths. The standalone USBTracer source-facing dependency graph is now closed against canonical `IOUSBFamily-424.4.1`, `IOKitUser-514.16.50`, `xnu-1504.15.3` and `libutil-21`; its private Snow header surface is explicitly bounded, and a build-only native PPC gate is prepared that never executes the tracer or mutates kdebug/USB state. The AppleRAID-4.0.6 open-source dependency graph is now closed against canonical `IOStorageFamily-116.1.41`, `CF-550.43`, `IOKitUser-514.16.50` and `xnu-1504.15.3`; `MediaKit.framework` is explicitly bounded to the `artest` diagnostic target as a closed Snow SDK/runtime interface, and an aggregate thin-PPC build gate is prepared. AppleRAID-4.0.6 is now source-closed across its KEXT/user-library graph with MediaKit explicitly bounded to the diagnostic `artest` target. The IOATAFamily-251.0.1 downstream producer/consumer chain into IOATAPIProtocolTransport-251.0.1 is also source-closed and has a chained native PPC gate. The overall source objective continues through separately sourced dependencies/donors and explicitly unresolved target/provider boundaries. PR #498 made no active source or count change; it reconciled the donor classifications and native qualification inventory with the accepted source frontier. PR #500 corrected the ApplePMU regression harness for Python 3.6 compatibility, and PR #501 recorded the verified 10/10 focused regression result, and PR #503 added structural regression coverage for the isolated ApplePMU project wiring, and PR #505 locked the non-active AppleOnboardAudio Onyx/Toonie native gate and corrected its AppleOnyx stub path regression. The native Darwin 10/PowerPC compile/link gate remains unexecuted.

**Current coverage:** 326 baseline source-project directories, plus incremental PowerPC modifications with per-change patches, provenance and regression tests. The earlier `libauto-141` Snow snapshot remains immutable under `src/releases/10.6/` as historical evidence, while the active Objective-C GC dependency is now based on Apple's exact archived late-Snow `libauto-141.2` source. Its pristine 115-file donor is retained under `historical/donors/libauto-141.2/`; `src/powerpc/libauto-141.2/` differs only in `auto.xcodeproj/project.pbxproj`, where the cumulative PowerPC build policy restores `ppc` and `ppc64` across PBXProject Debug/Release and `libauto.a` Debug/Release, closing the source-level PPC32/PPC64 `LibSystem → libauto` architecture edge while native qualification remains separate. The Leopard PPC bootloader donor `BootX-81` remains immutable under `src/releases/10.5.8/` and is now promoted as a separately identified PPC32 Snow working source under `src/powerpc/`: its boot-args revision/layout is reconciled to Snow XNU and it prefers Snow's MKext2 startup-cache path while retaining Leopard cache/loose-extension fallbacks. Active `kext_tools-180.2.1` now also publishes the OF BootX path and a `ppc` MKext2 slice; BootX is still not relabelled as a 10.6.8 Apple release member. The MacRISC2/MacRISC4 platform experts and their PCI, KeyLargo, MPIC and VIA foundation sources are recovered as exact Leopard donor snapshots; `AppleMPIC-1.5.3` is materialized unchanged under `src/powerpc/` after Snow Leopard XNU interrupt-controller/platform-expert review. `AppleMacRISC2PE-187.0.5` is now accepted for its main platform/CPU KEXT plus the four bundled platform-monitor KEXTs after Snow ApplePlatformExpert/IOCPU/power/PCI/PPC-machine-routine review. All implementation/header blobs remain donor-identical; the main target already carries PPC-only build policy, and the sole new source-tree delta adds `VALID_ARCHS = ppc` to Development/Deployment/Default for `Portable_PlatformMonitor`, `PB5_1_PlatformMonitor`, `Portable2003_PlatformMonitor`, and `Portable2004_PlatformMonitor`. The previously accepted embedded `IOPlatformFunction` target remains unchanged, and the donor-identical `PFParse` PBX tool is now separately source/API-accepted as a host-native utility with an explicit later PPC qualification gate. `MacRISC2CPU` dynamically matches `ApplePMU` and calls `sleepNow`, `setSpeedNow`, and `cpuReset` through `IOService::callPlatformFunction`, so PMU-dependent runtime behavior remains gated on the isolated non-active ApplePMU reconstruction and is not claimed by this source/build-policy acceptance. `AppleKeyLargo-172.3.1` is now also materialized unchanged after its four PPC-only targets were reconciled with Snow AppleMacIO/PCI/DBDMA/platform-function contracts and the restored IOPlatformFunction dependency; `AppleVIA-151.0.1` is materialized unchanged after Snow AppleMacIODevice/IOService/interrupt-controller review; `AppleMacRiscPCI-3.4` is now also materialized unchanged after Snow IOPCIFamily/IOMapper/export review of its PCI/HT/PCIe/AGP/DART paths. `AppleMacRISC4PE-204.0.9` is now also active working source after Snow Leopard platform/CPU/PM/PCI API review; its implementation blobs remain donor-identical and only its Xcode target metadata is patched so Development/Deployment/Default explicitly select and validate PPC. The ADB input stack and AppleI2C platform-bus sources are recovered in the donor area. `IOI2CFamily-111.0.2` is materialized unchanged under `src/powerpc/` from the exact 10.6.8 superproject gitlink, and `AppleI2C-400.0.3` is now also materialized unchanged as the companion `PPCI2CInterface` provider still required by Snow IOGraphics, AppleHWSensor and IOI2C user code. `IOADBFamily-6` is now active as the donor-complete PPC32 IOADB KEXT: all implementation/header blobs remain donor-identical, Apple's `IOPMUADBController` source/header phases and original PMU ADB personality are restored, and the sole donor delta remains `VALID_ARCHS = ppc`. The controller's dynamic `sendMiscCommand` and interrupt registration/deregistration contract is source-closed against the isolated non-active ApplePMU reconstruction; provider attachment, PMU interrupt delivery and ADB traffic remain native/runtime gates. The separately published historical `AppleCuda-110.0.2` source is also active with implementation blobs unchanged and PPC build policy, providing the concrete open `IOCudaADBController` path through active `AppleVIA-151.0.1`. `AppleADBKeyboard-239.1`, `AppleADBMouse-212`, and `AppleADBButtons-300` are now materialized as active PPC32 input-device KEXTs after direct review against the active IOADB core, Snow `IOHIDFamily-315.7.16`, IOService notification/platform-function APIs, and device-tree interfaces. Their implementation/header blobs remain donor-identical; Keyboard/Mouse add one target-level `VALID_ARCHS = ppc`, while Buttons adds the same constraint to Development/Deployment/Default. Mouse and Buttons depend on the accepted Keyboard service for trackpad timing/device flags, closing that source edge in the same increment. PMU-named device-tree paths remain hardware-layout behavior only; PMU-backed ADB is now source/API/build-policy accepted through the restored external `IOPMUADBController`, while the ApplePMU provider itself remains isolated and non-active pending native qualification and explicit promotion. The K2/Kauai/KeyLargo/Kiwi ATA/SATA controller sources are recovered as immutable Leopard boot-storage donors and the complete group is now represented as active working source. The K2 root/controller pair (`AppleK2SATARoot-105.2.2` + `AppleK2SATA-104.3.2`) is active unchanged after Snow IOPCI/IOATA/interrupt-controller review. `AppleKauaiATA-121.3.4` and `KeyLargoATA-111.3.1` are active unchanged after MacIOATA/DBDMA/provider review, including Kauai's Snow-compatible IOPolledInterface path. `AppleKiwiRoot-105.3.1` + `AppleKiwiATA-102.3.2` are now also active unchanged after IOATA/IOPCI/interrupt/platform-function API review; the controller's older embedded root header is retained because the only root method it consumes, `getLock(bool)`, is unchanged, while removable-bay platform-function data remains a runtime validation boundary. The Leopard thermal/fan/GPIO and DynamicPowerStep sources are recovered as immutable machine-management donors linked to the active PPC I²C/platform layer. `AppleThermal-101.3.2` is active after PPCI2CInterface/AppleMacIODevice/device-tree/PM review with a metadata-only PPC build patch. `AppleGPIO-131.0.0` is materialized as working source with all four KEXT targets reviewed/accepted and explicitly PPC-valid: AppleGPIO, MacIOGPIO, I2CGPIO and IOI2CDriveBayGPIO. Direct source review confirms the DriveBay ApplePMU fallback is disabled; its compiled interrupt path uses the accepted `platform-drivebay-sense-<phandle>` IOPlatformFunction resource, with device-tree data and interrupt behavior retained as later hardware-validation boundaries. `DynamicPowerStep-1.6.0` is now active after 10.6.8 configd/SystemConfiguration and IOKit power-management review; its C source remains donor-identical and the one-target legacy PBX project explicitly selects/validates PPC. `AppleFan-110.3.1` is now active working source after Snow AppleI2C/IOI2CFamily/IOService review; all implementation blobs remain donor-identical, while the previously unconstrained AppleK2Fan target now explicitly sets `VALID_ARCHS = ppc`. The built-in PowerMac `AppleGMACEthernet-159.3.1` source is recovered as an immutable networking donor and is now also materialized unchanged under `src/powerpc/` after source-level reconciliation with Snow Leopard IONetworkingFamily/IOPCIFamily; this establishes an editable working-source baseline, not build or hardware acceptance. The PowerMac `AppleI2S-101.3.1` and `AppleOnboardAudio-258.3.1` sources are recovered as exact onboard-audio donors; AppleI2S is materialized unchanged under `src/powerpc/` after Snow Leopard IOService/platform review, and AppleOnboardAudio is now also materialized with target-specific PPC32 acceptance for `AppleDBDMAAudio` plus its already-PPC `AppleDBDMAAudioLib` dependency after Snow IOAudioFamily/XNU DBDMA review. The modern AppleOnboardAudio provider, the published source-complete codec targets, the legacy Apple02Audio chain, and the I²C/GPIO/I²S/platform helpers are now source/API/build-policy accepted within their recorded boundaries. Optional `AppleiSubEngine` is now explicitly classified as an unavailable/proprietary runtime-provider boundary rather than a missing base-system source dependency: AppleOnboardAudio publishes only the interface header, recovered AppleUSBAudio-273.4.1 supplies no implementation, and the DBDMA consumer discovers the service dynamically and continues without it. OpenOnyx/Toonie remain non-active candidates behind native/packaging gates; `PPCI2CInterface` is represented by the restored AppleI2C companion source rather than treated as obsolete. The `AppleCore99NVRAM-111.3.1` and `AppleFlashNVRAM-105.4.0` sources are recovered as exact boot/platform-state donors and are now also materialized unchanged under `src/powerpc/` after Snow Leopard IONVRAMController, platform-registration and device-memory API review; build/link, attachment priority and flash-hardware behavior remain unverified. The `AppleMediaBay-102.3.1` source is recovered as an exact KeyLargo/MacIO ATA-bay donor and is now active under `src/powerpc/` after Snow AppleMacIO/IOService/IOATA and active KeyLargo `powerMediaBay` review; its implementation remains donor-identical while Xcode Development/Deployment/Default explicitly select and validate PPC. The `AppleRS232Serial-130.2.7` and `AppleSCCSerial-132.4.2` sources are recovered as exact IOSerialFamily/MacIO/DBDMA donors and are now active working source after Snow IOSerialFamily/AppleMacIODevice/IODBDMA/PM review; implementation blobs remain donor-identical while the serial KEXT build metadata explicitly constrains PowerPC. The exact `IOPCCardFamily-48`, `ApplePCCard16ATA-113` and `ApplePCCardATA-103.3.2` trees are recovered as a PC Card ATA donor chain and are active working source after Snow IOPCI/IOService/IOATA review. The core/ATA runtime targets remain PPC32-constrained, and the optional `ApplePMUPCCardEject` target is now also source/API/build-policy accepted with explicit `ARCHS = ppc` and `VALID_ARCHS = ppc`; its ApplePMU attachment, interrupt delivery and physical eject behavior remain native/runtime validation boundaries. The exact `AppleSym8xx-122.3.1` donor is now also materialized as active PPC32 working source after a direct port from the removed Leopard `IOSCSIParallelController`/`IOSCSIParallelCommand` ABI to Snow `IOSCSIParallelInterfaceController-211`: the Symbios PCI/register/script engine remains donor-derived, task storage and DMA now use Snow `SCSIParallelTask`/`IODMACommand`, 32-bit script-visible addresses are enforced, superclass-owned interrupt dispatch is used, public task-management requests that Snow cannot complete are explicitly rejected, and Development/Deployment/Default select `ppc`; see `docs/provenance/AppleSym8xx-122.3.1-snow-source.md`. The exact `Apple3Com3C90x-10` and `AppleIntel8255x-19` sources are recovered as a separate legacy PCI Ethernet donor layer and are now active PPC32 working source after Snow IONetworking/IOPCI, endian, DMA-width and power-management review; implementation blobs remain donor-identical, while accepted KEXT configurations explicitly constrain `ppc` and Intel's i386-only `Deployment-Embedded` configuration remains unaccepted for PowerPC. The exact public CMD646 root/controller sources are recovered as a PCI ATA donor pair with their public-version skew and provenance boundary retained explicitly and are now active unchanged working source after Snow IOATA/IOPCI and root/controller interface review: the root remains an official 10.5.1 release member while the controller remains separately labelled historical source rather than a relabelled release member. The original 17 materialized patches across 16 projects (including both IOUSBFamily project files) describe the initial import only, not the current total. Many projects remain upstream-identical and are **not yet PPC-adapted** merely because they appear here. In particular, architecture settings alone do not restore code paths, APIs, ABI compatibility or dependencies. Separately published and unavailable sources still require dependency closure.

**Restriction:** No compilation is permitted on PowerPC-Darwin.org. All changes here are source-only; do not claim build, link or hardware validation from source checks. Subsequent development must edit `src/powerpc/` and retain provenance, updating patch metadata when appropriate.

## Snow XNU System6.0 PowerPC compatibility exports

The working XNU now restores Snow's retained `System6.0` compatibility symbol
set for `ARCH_CONFIG=PPC`. The pristine 10.6.8 XNU tree keeps
`System6.0.ppc.exports` but gates symbol-set generation to i386/ARM; the active
PowerPC tree adds PPC back to that gate. This mirrors the Leopard-era
compatibility build policy while preserving Snow's own PPC export list rather
than importing a foreign symbol map.

The correction closes a source/build-policy edge shared by AppleCuda,
AppleMacRiscPCI and ApplePMU. It does not claim that the XNU symbol set or any
dependent KEXT has been compiled or linked. See
`docs/provenance/xnu-1504.15.3-system60-ppc-restore.md`.

## ApplePMU Snow provider-contract frontier

The historical Apple xnu-1.1 PMU implementation is pinned as donor evidence and
the complete later client contract is now mapped separately. Active Snow/Leopard
working-source consumers span IOI2CFamily/IOI2CControllerPMU, AppleI2C,
IOGraphics, MacRISC4, Snow XNU and the restored PowerManagement AutoWake/
AutoPower listener. Accepted MacRISC2, PC Card eject and PMU-backed ADB sources
add `cpuReset` and interrupt deregistration requirements.

The historical driver already provides the ApplePMU service, PMU transport,
direct misc-command path, RTC/NVRAM/ADB children and PMU protocol constants.
A non-active reconstruction at
`historical/reconstructions/ApplePMU-snow-adapter/` now supplies the mapped
later `IOPMU` and `callPlatformFunction` ABI, multi-client payload-stripped
interrupt fan-out, sleep/reset commands, the evidence-backed PowerMac
`0x7D + WOOF + selector` processor-speed transaction, and the unsolicited-PMU
interrupt bracket used around Snow's speed-change sleep.

The generic Snow ApplePMU user-client compatibility surface is reconstructed
from Apple's published AppleCuda behavior, including the PMU cookie, root-only
client creation, legacy AutoWake/AutoPower message redirects, root-domain
SleepNow, FileServer restart-on-power-loss, and typed `WakeOnRing` OSData
handling that returns `kIOReturnUnsupported` without inventing modem-ring PMU
hardware behavior. The root-domain AutoWakeSeconds
path is reconstructed as Snow-relative seconds plus the current PMU RTC,
programmed through the absolute four-byte `0x80` wake timer; zero disables it
through `0x82`. Scheduled power-on is independently reconstructed from
Apple's NewWorld `via-pmu-99` and `via-pmu-2000` plugins: AutoPowerSeconds
uses PMU `0x8E` selector `0x00` plus the absolute startup time, while
selector `0x02` disables it. Private AutoWakePriv/AutoPowerPriv now use the
same distinct hardware paths. The non-active provider-side `IOPMUPwrController` is now
reconstructed against Snow's platform-expert, power-source-list, IOService and
root-domain contracts. It creates at most the two Apple-published PMU battery
selectors, wires reconstructed `ApplePMUPowerSource` children as distinct
subclasses of Snow's public `IOPMPowerSource`, registers the environment
interrupt path, and defers PMU battery I/O off the transport workloop.
The isolated candidate now also contains a ppc-only ApplePMU KEXT target
and the pinned ApplePMU/AppleVIADevice/pmu personality. Its source phase contains
only the five later provider components and excludes the historical ADB/NVRAM
children. The provider-side source protocol and client-contract surface, including scheduled
power-on and explicit unsupported WakeOnRing compatibility behavior, is closed
at reconstruction level. The remaining provider-promotion frontier is native
PowerPC compile/link validation of that non-active target, followed by explicit
active-source promotion and runtime/hardware validation. No active ApplePMU
provider is accepted yet. See
`docs/provenance/ApplePMU-snow-client-contract.md`,
`docs/provenance/ApplePMU-snow-adapter-candidate.md`,
`docs/provenance/ApplePMU-snow-power-source-candidate.md`,
`docs/provenance/ApplePMU-snow-power-controller-candidate.md`,
`docs/provenance/ApplePMU-snow-build-target-candidate.md`,
`docs/provenance/ApplePMU-newworld-startup-timer-evidence.md`, and
`docs/provenance/ApplePMU-snow-userclient-compat-candidate.md`.

## Continuing source-level restoration

The PowerPC branch is the authoritative integration target. New changes must retain the upstream comparison, exact working-tree diff and source provenance; regression tests belong in the required source-graph workflow. The IOATA register guard, dyld architecture and assembly checks, Libsystem linker correction and XNU PPC KPI export generator are examples of subsequent work, not evidence of complete boot readiness.

The existing dependency-source inventory distinguishes release-exact vendored sources from external or closed-source dependencies. Source-tree project count is not a dependency-closure or successful-build metric. Full PPC32/PPC64 ABI checks, hardware drivers, kernel link and boot verification remain acceptance requirements.


## PowerPC AppleFan working source

`AppleFan-110.3.1` is now promoted under `src/powerpc/` after review
against the active AppleI2C/PPCI2CInterface, IOI2CFamily/IOI2CDevice and Snow
IOService power-management contracts.

All implementation source remains byte-identical to the immutable 10.5.8 donor.
Four KEXT targets already constrained `VALID_ARCHS` to PPC; the only working-tree
mutation adds `VALID_ARCHS = ppc` to the previously unconstrained
`AppleK2Fan` target.

See `docs/provenance/AppleFan-110.3.1-snow-source.md` and
`patches/AppleFan-110.3.1-ppc-k2fan-arch.patch`.


## PowerPC SCC and RS-232 serial working sources

`AppleRS232Serial-130.2.7` and `AppleSCCSerial-132.4.2` are now promoted under
`src/powerpc/` after source-level reconciliation against active
`IOSerialFamily-56`, Snow `AppleMacIODevice`, PowerPC `IODBDMA`, and IOService
power-management/platform-function APIs.

All implementation blobs remain byte-identical to the 10.5.8 donors. The
working-tree changes are build-policy only: `AppleRS574Serial` receives one
target-level `VALID_ARCHS = ppc`, while the three `AppleSCCSerial` target
configurations receive the same constraint.

See `docs/provenance/PowerPC-serial-snow-source.md` and the corresponding
`patches/Apple*Serial-*-ppc-arch.patch` files.

## PowerPC legacy PCI Ethernet working sources

`Apple3Com3C90x-10` and `AppleIntel8255x-19` are now materialized under `src/powerpc/` after source-level reconciliation against Snow `IONetworkingFamily-65.2.1`, `IOPCIFamily-144`, XNU power-management APIs, device endianness and physical-address width.

All implementation blobs remain byte-identical to their 10.5.8 donors. The active build-policy deltas restrict accepted configurations to PPC32: Apple3Com3C90x gains one target-level `VALID_ARCHS = ppc`; AppleIntel8255x gains the same constraint in Development and Deployment while its existing i386-only Deployment-Embedded configuration remains outside PowerPC acceptance.

See `docs/provenance/legacy-pci-ethernet-snow-source.md`.

## PowerPC CMD646 ATA working sources

`drvAppleCMD646Root-104.2.2` and `CMD646ATA-107.3.1` are now materialized unchanged under `src/powerpc/` after source-level reconciliation against Snow `IOATAFamily-251.0.1`, `IOPCIFamily-144`, XNU, and the root/controller provider interface. Both legacy projects already constrain `VALID_ARCHS = ppc`; no source or project mutation is introduced. The controller remains explicitly historical source with its public-version skew preserved.

See `docs/provenance/CMD646-ATA-snow-source.md`.

## PowerPC PC Card ATA working sources

`IOPCCardFamily-48`, `ApplePCCard16ATA-113` and `ApplePCCardATA-103.3.2`
are now materialized under `src/powerpc/` after source-level reconciliation
against Snow `IOPCIFamily-144`, XNU IOService and `IOATAFamily-251.0.1`.

All implementation blobs remain byte-identical to the 10.5.8 donors. Build
metadata now constrains the accepted core family KEXT and both ATA drivers to
`ppc`. The independent `ApplePMUPCCardEject` target is also source/API/build-policy accepted for PPC32. Its ApplePMU attachment, interrupt delivery/timeouts and physical eject behavior remain native/runtime/hardware gates.

See `docs/provenance/PCCard-ATA-snow-source.md`.

## PowerPC BootX / Snow startup-cache working source

`BootX-81` is now materialized under `src/powerpc/` as a Leopard donor adapted
for Snow Leopard PPC32/Open Firmware. The working source updates the booter's
`boot_args` handoff to Snow revision 2, adds/initializes Snow's `exdata` and
`exdatalen` fields, and prefers Snow's MKext2 cache at
`/System/Library/Caches/com.apple.kext.caches/Startup/Extensions.mkext` on
normal boots while retaining the prior Leopard mkext and loose-extension
fallbacks.

The active Snow `kext_tools-180.2.1` cache policy now adds the OF BootX path
and a `ppc` MKext2 slice on top of the earlier PPC kextcache restoration.
Snow `bless-71.3` and `IOKitUser-514.16.50` already retain the PPC BootX
bootinfo/CoreServices contracts.

This promotion is source-accepted for PPC32 only. See
`docs/provenance/BootX-81-snow-source.md`.


## PowerPC AppleOnboardAudio DBDMA engine working source

`AppleOnboardAudio-258.3.1` is now materialized under `src/powerpc/` as editable donor-derived source with a deliberately narrow acceptance boundary. `AppleDBDMAAudio` and its `AppleDBDMAAudioLib` dependency are reconciled against active Snow `IOAudioFamily-183.4.2` and XNU PowerPC DBDMA. All implementation blobs remain donor-identical; the only working-tree mutation adds `VALID_ARCHS = ppc` to the four AppleDBDMAAudio KEXT configurations. The static library already carried the same PPC constraint.

`AudioI2SControl`, `AudioDeviceTreeUpdater`, and `AppleDallasDriver` are accepted as bounded PowerPC targets after reconciliation of their KeyLargo, device-tree and GPIO/timing dependencies. The separately published `AppleHeathrow-122.0.3` platform driver is now materialized unchanged as the missing Heathrow-era platform-function provider consumed by the legacy Apple02Audio mux/power paths; it remains explicitly classified as a historical dependency rather than a 10.5.8/10.6.8 release member. The legacy `Apple02DBDMAAudio` engine and its private `Apple02DBDMAAudioFloatLib` are accepted as PPC32. `AppleScreamerAudio`, `AppleBurgundyAudio`, `AppleDACAAudio`, `AppleTexasAudio`, and `AppleTexas2Audio` are accepted as PPC32 codec targets after their project/runtime dependencies, PPCI2C/KeyLargo paths, Texas Dallas-service use, Snow KUNC API, and codec register access were reconciled. `Apple02Audio` is now accepted as their PPC32 superclass/provider after its real seven-source phase, seven PBX dependencies, embedded IOAudio/IOUSB/XNU KEXT contract, KeyLargo path, and restored AppleHeathrow mux/power selectors were reconciled; implementation blobs remain donor-identical and only its four KEXT configurations gain `VALID_ARCHS = ppc`. `AOAHALPlugin`, the final explicit Apple02Audio PBX dependency, is accepted as a PPC Snow-SDK-bound user-space bundle: its CoreFoundation and IOKit user interfaces are represented in the OSS graph, while CoreAudio remains an explicit external Snow SDK/framework ABI boundary. Optional `AppleiSubEngine` functionality remains outside source-graph acceptance because only its interface header is represented. The source-complete modern-provider plug-ins `AppleTAS3004Audio` and `AppleTopazAudio` are accepted as PPC32 source/build targets: their personalities match the modern `AppleOnboardAudio` KEXT, their IOAudio/kernel bundle contracts are represented, their implementation blobs remain donor-identical, and their four configurations each explicitly select `ppc`. The modern `AppleOnboardAudio` provider implementation and PPC32 build policy are now also accepted after its 30-file source phase, AppleMacIODevice/IOAudioDevice interfaces, AppleDBDMAAudio/IOAudio/IOUSB/XNU KEXT contract, KeyLargo/K2, AppleI2S, AppleI2C/PPCI2C and IOI2C selector paths, and explicit little-endian mapped-register access were reconciled. Apple's published `AppleOnyxAudio` and `AppleToonieAudio` targets remain include-only stubs and are not active source. Non-active reconstruction candidates are now staged under `historical/reconstructions/AppleOnboardAudio-258.3.1/`: the exact MIT/BSD-licensed PowerDarwin D94 `OpenOnyx` replacement for PCM3052/Onyx and an independently authored Toonie plug-in against Apple's published ABI using only pinned Linux v2.6.32 hardware-behavior evidence. The codeless `AppleIOI2CAudioCodec` personality remains metadata-only. Neither candidate is promoted into `src/powerpc/`; native Darwin 10 PowerPC compile/link qualification remains required, and OpenOnyx additionally needs an explicit aggregate-packaging change because it is a separate replacement KEXT rather than an `AppleOnyxAudio.kext` identity clone. Full aggregate package/runtime hardware coverage therefore remains incomplete even though the provider implementation itself is accepted. These increments therefore do not claim a complete onboard-audio stack. See the target-specific AppleOnboardAudio provenance records under `docs/provenance/`.


## PowerPC AppleHeathrow platform dependency

Apple's last published `AppleHeathrow-122.0.3` source is materialized unchanged at `src/powerpc/AppleHeathrow-122.0.3/`, exact tree `0e659c956a8461d098f0b1ae31e5e53757e458f7`. The legacy project already selects `ppc`, and Snow XNU retains the AppleMacIO, IOPlatformExpert, interrupt-vector, device-tree, power-management and PowerPC DBDMA interfaces consumed by the driver.

The source registers the exact `heathrow_*` platform selectors consumed by `AppleOnboardAudio-258.3.1` legacy mux/power code, closing that runtime provider edge without changing either implementation. This is a separately published historical dependency, not a release-membership claim. See `docs/provenance/AppleHeathrow-122.0.3-snow-source.md`.


## PowerPC ADB input-device working source

The exact Leopard `AppleADBKeyboard-239.1`, `AppleADBMouse-212`, and `AppleADBButtons-300` donors are now materialized under `src/powerpc/` with implementation/header/resource blobs unchanged. The only mutations constrain the KEXT targets to `ppc`. Their `IOADBDevice` personalities and IOADB register/handler APIs close against active `IOADBFamily-6`; their keyboard/pointing interfaces close against active `IOHIDFamily-315.7.16`. Mouse trackpad logic and Buttons notifications explicitly target the accepted `AppleADBKeyboard` service. Legacy `via-pmu` device-tree lookups remain hardware-layout evidence only. The donor-identical PMU-backed `IOPMUADBController` is now active and source/API/build-policy accepted as an external ApplePMU consumer; ApplePMU itself remains an isolated non-active provider pending native qualification and explicit promotion. See `docs/provenance/adb-input-devices-snow-source.md`.


## PowerPC configd-293.8 desktop dependency closure

The accepted `configd-293.8` desktop tree remains unchanged at
`bd7319c67eb751a0c744d2761526664c04461c5f`, derived from pristine release tree `4464e775e1623031a5a749ec1c93a35b9907d32e` by the already accepted project-only PPC32 target metadata delta. Its 23 accepted PPC32 desktop
targets now have an explicit dependency classification: the PPP controller
headers/MIG definition close against active Snow `ppp-412.5`; CoreFoundation,
IOKit, Security, libedit, libbsm and AppleTalk are represented by active source
components; SystemConfiguration.framework and the six static plugin-library targets remain project-internal.

The AppleInternal `AspenSDK.xcconfig` and `IndigoSDK.xcconfig` references are
not consumed by any of the 46 accepted desktop Debug/Release configurations;
they belong to the still-deferred embedded configurations. ApplicationServices
and System.framework private headers remain explicit Snow SDK compile/link
interfaces rather than missing configd implementation source.

A full PPC32 native gate for all 23 accepted desktop targets is prepared at
`tools/native-configd-293.8-ppc-build.sh` and is included in the aggregate
native qualification suite. No native configd build or runtime/network result
is claimed yet. See
`docs/provenance/configd-293.8-desktop-dependency-closure.md`.


## PowerPC libstdcxx_40-5 reviewed Snow source

`libstdcxx_40-5` is source-reviewed and accepted unchanged from the exact
10.6.8 Apple snapshot. The active and pristine trees are both
`498ad57eb47cf7a9776263bd1fa6e14fe8d84d39`.

This component deliberately passes `--disable-multilib` to its GCC 4.0.0
configure step because Apple's `GNUSource.make` configures, builds and
installs each architecture in `RC_ARCHS` independently, then combines those
per-architecture install roots with `merge-lipo`. Its post-install rules
explicitly handle a `ppc64` library directory and `powerpc64-apple-darwin`
C++ headers. Unlike `libstdcxx-39`, it has no `noppc64.patch` suppression
in its applied patch list. The generic GCC `t-darwin8` multilib declarations
therefore do not need to be uncommented for this Apple wrapper.

No source mutation is introduced by this acceptance. See
`docs/provenance/libstdcxx_40-5-ppc-source-audit.md`. No compilation,
linking or runtime validation is performed on PowerPC-Darwin.org.

## PowerPC libtelnet-8 reviewed Snow source

`libtelnet-8` is accepted unchanged from the exact 10.6.8 Apple source tree
`382c871cb9284d7a61b78fc21f4504b6f9d82e26`. Its release-control
`Makefile` declares a `staticlib` and includes
`CoreOS/ReleaseControl/BSDCommon.make`; it does not impose a local
Intel-only `RC_ARCHS` list. Snow `CoreOSMakefiles-63` maps the inherited
`RC_ARCHS` set to compiler `-arch` flags through `CC_Archs` and
`CC_Flags`, so PPC32 remains selectable through the normal build-policy
path.

The Leopard `libtelnet-7` to Snow `libtelnet-8` delta is one upstream
commit. It moves the project to the CoreOS release-control Makefile and adds an
`#ifdef ENCRYPTION` guard around `auth_encrypt_user()` after encryption is
disabled in the Snow default flags. The reviewed C/header tree contains no
x86-only architecture guard requiring a PowerPC source fork.

No source mutation is introduced. See
`docs/provenance/libtelnet-8-ppc-source-audit.md`. No compilation, linking,
network authentication, Kerberos/RSA operation or runtime validation is
performed on PowerPC-Darwin.org.

## PowerPC libutil-21 reviewed Snow source

`libutil-21` is accepted unchanged from the exact 10.6.8 source tree
`0150d759b3132f58fbcc311af7f25af6fc80a50b`. Its manual Makefile feeds
XBS `RC_CFLAGS` to both C/C++ compilation and dylib linking, so PowerPC
architecture selection is preserved without a component-local Xcode selector.

The Snow architecture-sensitive helper `reexec_to_match_kernel.c` is
CPU-family-neutral: it reads the current Mach-O `cpu_type_t`, derives the
kernel CPU type from `host_basic_info`, adds `CPU_ARCH_ABI64` when the
kernel is LP64, and passes that CPU type to `posix_spawnattr_setbinpref_np`.
The storage helpers use `off_t`, `uint64_t` block counts and
`uint32_t` block sizes rather than x86-specific width assumptions. The
`libutil-20 → libutil-21` upstream delta only adds the `MNT_CPROTECT`
mount-option definition.

No source mutation is introduced. See
`docs/provenance/libutil-21-ppc-source-audit.md`. No compilation, linking,
disk writes, process re-exec or runtime validation is performed on
PowerPC-Darwin.org.

## PowerPC libxml2-21.11.1 reviewed Snow source

`libxml2-21.11.1` is accepted unchanged from the exact 10.6.8 Apple tree
`72340bc682b64623434ce3e69da19bc94712a3f2`. The CoreOS GNU wrapper uses
the inherited multi-architecture compiler environment for one configure/build
tree, so configure-time ABI probes were reviewed explicitly. This libxml2
version does not generate `WORDS_BIGENDIAN`, `SIZEOF_*`,
`AC_C_BIGENDIAN`, or `AC_CHECK_SIZEOF` results. Its remaining configure
checks are feature/API checks whose Darwin results are not split by PPC vs
Intel width or byte order.

The C/header source contains no PPC/x86 implementation-selection preprocessor
branch. Network port serialization uses `htons`; size-sensitive internal
paths use native `sizeof(...)` expressions rather than a configure-fixed
pointer/long width. The `libxml2-21 → 21.11.1` update changes Darwin source
only in parser and XPath correctness/error-handling code; its other changed
paths are Windows build/version metadata.

No source mutation is introduced. See
`docs/provenance/libxml2-21.11.1-ppc-source-audit.md`. No compilation,
linking, XML parsing, ICU operation or runtime validation is performed on
PowerPC-Darwin.org.

## PowerPC libxslt-10.9.1 reviewed Snow source

`libxslt-10.9.1` is accepted unchanged from the exact 10.6.8 Apple tree
`cff2edcf28f212c50daf3058e1921d8bf4829540`. Like libxml2 it uses the
CoreOS GNU wrapper, so the shared configure/build tree was reviewed for
architecture-dependent generated constants. This libxslt tree has no
`WORDS_BIGENDIAN`, `SIZEOF_*`, `AC_C_BIGENDIAN` or
`AC_CHECK_SIZEOF` configuration result and no PPC/x86 source-selection
branch. Pointer-sized allocations use native `sizeof(void *)`.

The `libxslt-10.1 → 10.9.1` delta is two upstream commits. The only Darwin
C-source change is `libxslt/functions.c`; its `generate-id()` path changes
from an unsigned-long address-derived value to a signed `long` pointer
difference relative to the owning document. Darwin's ILP32/LP64 ABIs keep
`long` at pointer width for PPC32 and PPC64, so the change does not require a
PowerPC fork. Other changed paths are plist/Windows build/version support.

No source mutation is introduced. See
`docs/provenance/libxslt-10.9.1-ppc-source-audit.md`. No compilation,
linking, XSLT execution, EXSLT operation or runtime validation is performed on
PowerPC-Darwin.org.

## PowerPC llvmCore-2120 reviewed Snow source

`llvmCore-2120` is source-reviewed and accepted unchanged from the exact
10.6.8 Apple snapshot. The active and pristine trees are both
`5518b8dbe1bb7b1582cc478b6b576577dfa0e950`.

Apple's XBS wrapper explicitly defaults `RC_ARCHS := ppc i386` and passes
those architectures to `build_llvm`. LLVM configure maps `powerpc*`
targets to `PowerPC`, enables the PowerPC JIT path, and includes PowerPC in
both the all-target and host-only target-selection logic. The backend is
present as `LLVMPowerPCCodeGen` with `TARGET = PPC`.

The `llvmCore-2118 → llvmCore-2120` update is one upstream commit. It changes
generic vector legalization/InstCombine code plus X86-specific lowering and
tests; it does not remove, disable or replace the PowerPC target path. No
PowerPC-specific source correction is required.

No source mutation is introduced. See
`docs/provenance/llvmCore-2120-ppc-source-audit.md`. No compilation, linking,
LLVM tool execution, JIT execution or runtime validation is performed on
PowerPC-Darwin.org.

## PowerPC llvmgcc42-2118 Darwin 10 PPC64 multilib restoration

`llvmgcc42-2118` retains Apple's PPC compiler path, but the Snow-specific
`powerpc-*-darwin1[0-9]*` configuration omitted
`rs6000/t-darwin8` even though the Darwin 8/9 branch includes it.
That fragment defines `MULTILIB_OPTIONS = m64` and
`MULTILIB_DIRNAMES = ppc64`.

The omission is incompatible with the PowerPC Snow objective. Apple's wrapper
still defaults `RC_ARCHS := ppc i386`, translates `ppc` to `powerpc`,
and its install logic explicitly expects PPC64 libgomp output under
`lib/ppc64`. The active PowerPC tree therefore restores
`rs6000/t-darwin8` for the Darwin 10+ `powerpc` target.

The separate `powerpc64-*-darwin*` target is deliberately left unchanged:
it continues to omit `t-darwin8` to avoid building multilibs inside an
already-64-bit target.

The pristine Snow tree remains locked at
`27ca0b6f5232f349777a1db57f99fc0e38cd834a`; the corrected active tree is
`b4faf227fa75db78c8f1faea1aae4dd98031b49c`. Only `gcc/config.gcc`
differs. See
`docs/provenance/llvmgcc42-2118-darwin10-ppc64-multilib.md`.

No compilation, linking, compiler execution, lipo operation or runtime
validation is performed on PowerPC-Darwin.org.

## PowerPC lsof-42 reviewed Snow source

`lsof-42` is accepted unchanged from the exact 10.6.8 Apple source tree
`5bab7e014fedc4cb729e9056f79ba52026b69afa`.

The Darwin Configure path recognises Darwin 10 as `LSOF_VERS=1000`, and
Apple's wrapper patches that branch to use the XBS compiler and SDKROOT while
clearing the unsupported marker. The same wrapper explicitly installs manual
text stating support for Mac OS X 10.5/10.6 on Intel and PowerPC systems.
The active libproc dialect contains no PPC/i386/x86_64/LP64 source-selection
branch.

The `lsof-41 → lsof-42` Snow update is one commit and changes only the Apple
top-level Makefile, adding CC/SDKROOT handling for Darwin 9/10 configuration.
No Darwin implementation source changes.

No source mutation is introduced. See
`docs/provenance/lsof-42-ppc-source-audit.md`. No compilation, lsof
execution, process inspection or runtime validation is performed on
PowerPC-Darwin.org.

## PowerPC lukemftp-12 reviewed Snow source

`lukemftp-12` is accepted unchanged from the exact 10.6.8 Apple source tree
`a3c5bc99f21e54829a8441a91954ae39005dcc45`. Snow Leopard uses this same
tag from 10.6 through 10.6.8.

The embedded tnftp configuration has no `AC_C_BIGENDIAN`,
`AC_CHECK_SIZEOF`, `WORDS_BIGENDIAN` or generated `SIZEOF_*` policy.
Its GNU config helpers recognise PowerPC/PowerPC64 and Darwin, and the Darwin
config.guess path preserves a PowerPC processor result. FTP IPv4 address/port
serialization uses `htonl`/`htons`.

Apple's applied patches alter manual installation, libedit detection and Xsan
preallocation. The Xsan path computes allocation length from the existing
`off_t` transfer-size/restart values; it introduces no fixed-width Intel
assumption.

No source mutation is introduced. See
`docs/provenance/lukemftp-12-ppc-source-audit.md`. No compilation, FTP
network operation, Xsan preallocation or runtime validation is performed on
PowerPC-Darwin.org.

## PowerPC lukemftpd-41 reviewed Snow source

`lukemftpd-41` is accepted unchanged from the exact 10.6.8 Apple source
tree `9600055f3d62fbf802b1cb6b7e1d009f448336bf`. Every Snow Leopard
manifest from 10.6 through 10.6.8 uses this same tag.

The embedded tnftpd GNU configuration contains no endian or word-size
configure result (`AC_C_BIGENDIAN`, `AC_CHECK_SIZEOF`,
`WORDS_BIGENDIAN`, or `SIZEOF_*`). Its standard config helpers recognise
PowerPC/PowerPC64 Darwin. FTP network port/address compatibility paths use
`htons`/`htonl`, while file/transfer offsets use native `off_t`.

Apple's applied patches cover PAM integration, username handling, filesystem
and manual-page policy, directory traversal, and other ftpd behavior. They do
not select Intel source, replace PowerPC configuration, or introduce a
fixed-width endian assumption.

No source mutation is introduced. See
`docs/provenance/lukemftpd-41-ppc-source-audit.md`. No compilation, daemon
execution, authentication, FTP/network operation or runtime validation is
performed on PowerPC-Darwin.org.

## PowerPC mail_cmds-24 reviewed Snow source

`mail_cmds-24` is accepted unchanged from the exact 10.6.8 Apple source
tree `bda0c8c42da67ca67d4003bff8d1202adec784d2`. Every Snow Leopard
manifest from 10.6 through 10.6.8 uses this same tag.

The five command targets (`biff`, `comsat`, `from`, `mail`, and
`msgs`) use Apple's `BSDCommon.make` build path and contain no
component-local `ARCHS`, `VALID_ARCHS`, PPC exclusion, or Intel-only
source selector. Architecture selection is therefore inherited from XBS.

The `mail_cmds-22 → 24` update is one upstream commit. Its main change is
migration from legacy PB project metadata to BSDCommon Makefiles and
documentation; the small C-source delta adds `strlcpy`, simplifies one
character-loop increment, and changes one pointer-width diagnostic expression.
None of those changes remove or redirect the PowerPC build path.

No source mutation is introduced. See
`docs/provenance/mail_cmds-24-ppc-source-audit.md`. No compilation, mail
delivery, mailbox mutation or runtime validation is performed on
PowerPC-Darwin.org.

## PowerPC mailman-132.2 reviewed Snow source

`mailman-132.2` is accepted unchanged from the exact 10.6.8 Apple tree
`8ae12f07d44f91bbabf5258a3eddab0c49d07da9`.

Snow evolves from `mailman-132` (10.6–10.6.2) to `132.1`
(10.6.3–10.6.6) and `132.2` (10.6.7–10.6.8). The final update repackages
Mailman 2.1.14 as `Mailman.Bin/mailman-2.1.14.tgz` rather than an expanded
source directory.

The Apple wrapper leaves `RC_ARCHS` command-line overridable and passes
XBS `RC_CFLAGS` into Mailman as `BI_RC_CFLAGS`. Apple's patch then appends
`BI_RC_CFLAGS` to the core CFLAGS and to the bundled Python extension
setup CFLAGS. No Intel architecture is hard-coded in the wrapper or patch.

No source mutation is introduced. See
`docs/provenance/mailman-132.2-ppc-source-audit.md`. No compilation,
extension build, Mailman daemon operation, mail delivery or runtime validation
is performed on PowerPC-Darwin.org.

## PowerPC man-14 reviewed Snow source

`man-14` is accepted unchanged from the exact 10.6.8 Apple source tree
`affe3bcdd6d79d9bc06b7c6789677f9ebfb004bb`; the same tag is used by
every 10.6.x release.

The component uses Apple's standard GNU-source wrapper. Its expanded source
and Apple patch stack contain no PPC exclusion, Intel-only source selector,
or fixed-endian build policy. The patches change manpath, shell-safety,
formatting/configuration and install behavior without narrowing architecture.

No source mutation is introduced. See
`docs/provenance/man-14-ppc-source-audit.md`. No compilation or man-command
runtime validation is performed on PowerPC-Darwin.org.

## PowerPC memcached-6 reviewed Snow source

`memcached-6` is accepted unchanged from the exact 10.6.8 Apple tree
`01e06bf543674c5e320a5ba4b595550a5cb3cc41`; the same tag is used by
every 10.6.x release.

Apple's wrapper uses `GNUSource.make` without a local architecture override.
The packaged memcached 1.2.8 source explicitly detects host endianness during
configure and defines `ENDIAN_BIG` or `ENDIAN_LITTLE`; its hash
implementation has separate big-endian and little-endian paths. GNU platform
helpers also recognise PowerPC/PowerPC64 and Darwin.

No source mutation is introduced. See
`docs/provenance/memcached-6-ppc-source-audit.md`. No compilation, server
startup, cache/network operation or runtime validation is performed on
PowerPC-Darwin.org.


## AppleOnboardAudio published-source gap closure

The accepted `AppleOnboardAudio-258.3.1` working source now closes two defects
left by Apple's published source export. `HardwarePluginType` now appends the
missing `kCodec_PCM3052` and `kCodec_NumberOfTypes` members consumed by the
I2C platform layer without changing existing codec values.
`AppleDBDMAClip.c` now supplies the declared-and-called
`convertNanosToPercent` helper used by AppleDBDMAAudio CPU profiling.

Both corrections were independently identified in PowerDarwin D90/D93 and were
reconciled against this repository's exact donor before application. This is
source/link-closure work only; no compile or runtime claim is added.
PowerDarwin's OpenOnyx replacement and the independently authored
AppleToonieAudio candidate are now both staged as non-active reconstruction
candidates under `historical/reconstructions/AppleOnboardAudio-258.3.1/`.
Their native PPC compile/link gate remains outstanding, and OpenOnyx retains
its separate aggregate-packaging boundary. See
`docs/provenance/AppleOnboardAudio-258.3.1-source-gap-closure.md` and
`docs/provenance/AppleOnboardAudio-258.3.1-missing-codec-reconstructions.md`.

## AppleOnboardAudio missing-codec reconstruction candidates

The published AppleOnboardAudio target graph still contains implementation-empty
`AppleOnyxAudio` and `AppleToonieAudio` plug-ins. Non-active reconstruction
candidates are now staged under
`historical/reconstructions/AppleOnboardAudio-258.3.1/` without changing the
canonical Apple source tree or Xcode target graph.

`OpenOnyx/` is an exact copy of the MIT/BSD-licensed PowerDarwin D94 donor pinned
at `3b611607d1e5c73b8edfa289408c987d635691af`; its AppleOnboardAudio
personality and PCM3052 path match the published Onyx contract. It remains a
separate replacement KEXT (`io.github.nyg.driver.OpenOnyx` / `OpenOnyxAudio`),
not an identity clone of the empty `AppleOnyxAudio.kext`; later promotion must
therefore make an explicit aggregate-packaging change rather than silently
substituting bundle identities.
`AppleToonieAudio/` is an independent implementation of Apple's published
plug-in ABI using only the narrow hardware behavior independently documented by
upstream Linux v2.6.32: output-only DAC, 16/24-bit PCM, 32/44.1/48/88.2/96 kHz,
no codec register bus, and no codec-specific suspend/resume sequence. GPL
implementation text is not copied.

The candidates remain outside `src/powerpc/` pending the prepared native gate
`tools/native-aoa-missing-codecs-ppc-build.sh`. That gate compiles/links the
Toonie overlay through Apple's existing target and OpenOnyx against the accepted
AppleOnboardAudio headers on Darwin 10 PowerPC, inspects thin-PPC Mach-O output,
and does not load either KEXT. See
`docs/provenance/AppleOnboardAudio-258.3.1-missing-codec-reconstructions.md`.


## AppleUSBAudio-273.4.1 Snow donor promotion

`AppleUSBAudio-273.4.1` is now first-class active source at
`src/powerpc/AppleUSBAudio-273.4.1/`, with an immutable byte-identical donor
at `historical/donors/AppleUSBAudio-273.4.1/`. The pinned donor commit is
`62fcb03e2c2ea5c5335b4b488d897d8f7a5ca020`; both trees are `190af8ba12e60d5a9422ee90429ab4dccd707849` and contain the complete 20-file
Apple source import.

DarwinBuild build `10F569` selects version 273.4.1 for Mac OS X 10.6.4.
The 10.6.5, 10.6.6, 10.6.7 and 10.6.8 build descriptions inherit forward
without overriding AppleUSBAudio, so 273.4.1 remains the selected 10.6.8
project. It is absent from Apple's separate 326-project OSS release manifest
and is therefore classified as an additional Snow dependency/donor rather than
an official manifest member.

No source mutation is required for PowerPC: Apple's KEXT and float-library
configurations already include `ppc`. The active Snow IOAudioFamily and
IOUSBFamily sources satisfy the project's published dependency classes.
`AppleiSubEngine` is not present in this AppleUSBAudio source; the optional
iSub provider remains a separate dynamic-service boundary.

Native compile/link qualification is prepared by
`tools/native-appleusbaudio-273-ppc-build.sh`; no KEXT load, USB transaction,
audio I/O or hardware result is claimed. See
`docs/provenance/AppleUSBAudio-273.4.1-snow-donor.md`.


## libauto-141.2 exact Snow dependency and PowerPC LibSystem paths

Apple's exact archived late-Snow `libauto-141.2` source is the active
Objective-C GC dependency. The original archive is pinned by SHA-256
`8b2be345f1959fb79bacca16a7907d53eaa2bdb9ff0563bf9bbdcdc16ef067fb`;
its pristine 115-file Git tree is
`67b88e8ab6dbdf598a68347e6c7d43d46f1aa3f8` under
`historical/donors/libauto-141.2/`.

The earlier `src/releases/10.6/libauto-141/` snapshot remains immutable
historical evidence but is no longer the active dependency. Direct comparison
shows 59 changed/added/removed entries between 141 and 141.2, so the exact
141.2 recovery materially supersedes the interim active tree admitted by PR
#458 rather than merely relabelling it.

Exact 141.2 retains explicit PPC32 and PPC64 implementation paths. PPC64 uses
64-bit arena geometry, PowerPC64 thread-state capture, 64-bit reservation
atomics and explicit stack-frame loads; the pinned Apple `autozone-77.1`
predecessor independently demonstrates `ppc64` project policy. The Snow
`LibSystem` aggregate depends on `libauto.a` plus the compatibility
`libauto.dylib`. The compatibility target inherits PBXProject architectures,
so cumulative closure requires PowerPC64 on project Debug/Release as well as
the static target's Debug/Release lists.

The active tree therefore restores `ppc` and `ppc64` across those four
lists and remains donor-identical everywhere else, producing tree
`75246298197b90146f0e93db3bcc01c71b6f0e5d`.

Separate native qualification gates are prepared for thin PPC32 and PPC64:
`tools/native-libauto-141.2-ppc-build.sh` and
`tools/native-libauto-141.2-ppc64-build.sh`. No LibSystem integration,
Objective-C GC runtime or G5 execution claim is made. See
`docs/provenance/libauto-141.2-objc-gc-dependency.md` and
`docs/provenance/libauto-141.2-ppc64-source.md`.


## ApplePMUPCCardEject PPC32 source closure

The optional `IOPCCardFamily-48/ApplePMUPCCardEject` KEXT is now accepted at
source/API/build-policy level. Its implementation, plist and superclass remain
byte-identical to the immutable Leopard donor. Development, Deployment and
Default explicitly select and validate `ppc`.

The target's Snow dependencies close against active source:
`IOPCCardEjectController` retains the request/eject lifecycle,
`IOPCIFamily-144` retains the `IOPCIDevice` provider, and Snow XNU retains
`serviceMatching`, `waitForService` and `callPlatformFunction`. The PMU
consumer surface exactly matches the reconstructed ApplePMU client contract:
`sendMiscCommand`, interrupt registration and deregistration.

The KEXT remains optional and is not an aggregate dependency of the core PC
Card family. ApplePMU provider attachment, PMU interrupt delivery/timeouts and
physical card ejection remain runtime/hardware gates. See
`docs/provenance/IOPCCardFamily-48-pmu-eject-snow-source.md`.
