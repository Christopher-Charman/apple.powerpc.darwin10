# Current PowerPC source status

This page is the concise, point-in-time source-reconciliation status for the canonical `PowerPC` branch. Detailed component evidence lives under [`docs/provenance/`](provenance/); the working-tree contract is documented in [`POWERPC_DEVELOPMENT_TREE.md`](POWERPC_DEVELOPMENT_TREE.md).

**Source state read back from canonical `PowerPC` at `d7a7fea3b1ecfbc4d782bf3fd6c69324f19c231e` on 27 December 2026. PR #495 closes the accepted `AppleRAID-4.0.6` KEXT/user-library/diagnostic source dependency boundary, explicitly limiting closed `MediaKit.framework` to the `artest` diagnostic target. PR #496 closes the `IOATAFamily-251.0.1` downstream producer/consumer boundary into accepted `IOATAPIProtocolTransport-251.0.1`, with a chained native PPC qualification gate. PR #497 synchronizes those closures, PR #498 reconciles the donor policy and native qualification inventory without changing active source counts, PR #500 corrects the ApplePMU regression harness for the owned Python 3.6 environment, and PR #501 records its verified 10/10 focused regression result, and PR #503 adds structural regression coverage for the isolated ApplePMU project wiring, and PR #505 locks the non-active AppleOnboardAudio Onyx/Toonie native gate and corrects its AppleOnyx stub path regression. ApplePMU remains isolated and non-active pending native Darwin 10 PowerPC compile/link qualification, explicit promotion, and later runtime/hardware validation. The ordered Apple 10.6.8 manifest source-reconciliation sequence remains complete through `zsh-53`; separately sourced dependency/donor closure and build-gated candidate promotion remain active.**

| Measure | Current value |
| --- | ---: |
| Official Apple 10.6.8 baseline projects | 326 |
| Active `src/powerpc/` component directories | 374 |
| Separately sourced active PowerPC/dependency components beyond the 10.6.8 baseline | 48 |
| Baseline component trees currently different from pristine 10.6.8 | 176 |
| Baseline component trees currently byte-identical to pristine 10.6.8 | 150 |
| Component-level `*-ppc-source-audit.md` records | 79 |
| Matching source-audit regression tests | 79 |
| Total provenance documents under `docs/provenance/` | 404 |

These counts describe source state only. They are not a count of successfully compiled, linked, booted or hardware-validated components.

### Status-maintenance rule

When a merge changes a baseline component tree, active component inventory, provenance inventory, or reviewed-unchanged audit count, recompute the values directly from the canonical `PowerPC` Git tree and update `README.md`, this page, and `PPC_WORKING_SOURCE_TREE.md` together. Do not advance point-in-time counts or the reconciliation frontier from a prepared branch before that branch is merged.

## Acceptance states

A component in `src/powerpc/` can be in one of several distinct states:

- **Pristine comparison only:** present because the complete 10.6.8 baseline is tracked, but not yet source-accepted for PowerPC.
- **Reviewed unchanged:** the active tree remains byte-identical to the pinned Apple source because source/build-policy/ABI/endian review found no demonstrated PowerPC correction to make. Acceptance requires explicit provenance and a regression test that locks the reviewed boundary.
- **PowerPC-adapted:** the active tree differs from pristine because a demonstrated incompatibility has been restored or adapted. The exact diff, rationale and provenance must remain reviewable.
- **Separately sourced dependency/donor:** required source that is not an official 10.6.8 manifest member is tracked with its own provenance class and compatibility boundary.
- **Unaccepted or unresolved:** source may be present for comparison, but missing dependencies, private interfaces, incomplete targets or unverified compatibility prevent source acceptance.

A source-accepted component is still not equivalent to a built or runtime-accepted component.

## Current reconciliation frontier

The latest source-reconciliation wave is:

- PR #337 — `python_modules-23`: accepted unchanged after package/source review.
- PR #338 — `rcs-14`: accepted unchanged after build-policy and source review.
- PR #339 — `remote_cmds-22.1`: accepted unchanged after network byte-order and final Snow-delta review.
- PR #340 — `removefile-17`: accepted unchanged after type-width and build-policy review.
- PR #343 — `ruby-75.3`: PowerPC-adapted by restoring the installed Ruby native-extension fallback from Intel-only `-arch i386 -arch x86_64` to `-arch ppc -arch i386`, preserving explicit `ARCHFLAGS`/`RC_ARCHS` overrides.
- PR #344 — `ruby_dnssd-6`: reviewed unchanged behind that restored Ruby extension policy; the platform-`ruby` gem rebuilds its `mkmf` extension against the active Ruby architecture.
- PR #345 — `ruby_libxml-8`: reviewed unchanged; the platform-`ruby` gem rebuilds through `ext/libxml/extconf.rb`, inherits the accepted Ruby PPC extension policy, and closes against accepted `libxml2-21.11.1`.
- PR #346 — `samba-235.7`: reviewed unchanged; Apple's canonical build iterates `RC_ARCHS`, translates `ppc` to `powerpc` for configure, and Samba's generic non-i386 SMB byte-order path is architecture-independent.
- PR #347 — `screen-19`: independently accepted the existing one-line `ARCHS = ppc` Xcode correction; all non-project source remains pristine and Darwin PTY/login behavior is architecture-neutral.
- PR #349 — `security_authtrampoline-36090`: PowerPC-adapted by explicitly selecting and validating `ppc` on the Development/Deployment/Default native executable target configurations; PBXProject settings and all implementation/header blobs remain unchanged.
- PR #350 — `security_certificates-50002`: reviewed unchanged; the component contains only aggregate/legacy packaging targets, shell scripts and certificate/keychain/plist data with no compilable source or Mach-O payload.
- PR #351 — `security_certtool-36090`: PowerPC-adapted by explicitly selecting and validating `ppc` on the Development/Deployment/Default native `certtool` executable configurations; PBXProject settings and Snow ECDSA/derive implementation changes remain untouched.
- PR #352 — `security_crlrefresh-36090`: PowerPC-adapted by explicitly selecting and validating `ppc` on the Development/Deployment/Default native `crlrefresh` executable configurations; its sole implementation source remains byte-identical to the PPC-era predecessor.
- PR #354 — `security_dotmac_tp-38498`: PowerPC-adapted by explicitly selecting and validating `ppc` on the source-bearing `dotmac_tp.bundle` Development/Deployment/Default configurations; the sibling `security_dotmac_tp.framework` target is headers-only and remains architecture-neutral, while the Snow HTTP Digest implementation change is preserved.
- PR #359 — `security_ocspd-55005`: normalized the existing PPC correction by moving `ppc`/`VALID_ARCHS = ppc` to all Development/Deployment/Default configurations of the source-bearing `ocspd` native target, restoring PBXProject configurations to Apple's pristine Snow settings and preserving the later OCSP/CRL network rewrite.
- PR #361 — `security_systemkeychain-39457`: selected and validated `ppc` across Development/Deployment/Default for all four source-bearing tool targets (`systemkeychain`, `tokenadmin`, `codesign`, `csreq`), while retaining Apple's Snow target modernization, codesigning/keychain source changes, aggregate target, and PBXProject policy.
- PR #363 — `securityd-40600`: selected and validated `ppc` across all four configurations of the source-bearing native `securityd` daemon target, preserving Apple's Snow authorization/audit/IPC/DTrace modernization, explicit shared-memory byte-order conversion, aggregate targets, and PBXProject policy.
- PR #365 — `shell_cmds-149`: accepted unchanged after static review confirmed byte identity with pristine Snow, XBS `RC_ARCHS` propagation through `BSDCommon.make`/`Common.make`, and explicit `__ppc__`/`__ppc64__` handling in `uname`.
- PR #368 — `smb-431.11`: independently revalidated the cumulative PR #64/#145 state without reapplying patches; the active tree differs from pristine only in the Xcode project, with exactly 16 PPC32 validity restorations plus two Leopard-supported PPC64 `libsmb.a` restorations.
- PR #369 — `srm-6`: accepted unchanged after confirming exact active/release tree identity, the shared `srm-6` lineage across late Leopard and all Snow manifests, GNU/XBS `RC_ARCHS` propagation, no CPU/endian implementation selectors, and an architecture-neutral guard for the plist's empty-file verbose divide-by-zero fix.
- PR #370 — `subversion-40.2`: accepted unchanged after confirming exact active/release identity, GNU/XBS architecture propagation, Apple packaging preservation of `RC_CFLAGS`/`CFLAGS` through libtool and language bindings, and upstream Darwin PowerPC/PowerPC64 Autoconf recognition.
- PR #371 — `sudo-46`: restores the historically evidenced PPC32 product at project scope and makes the checked-in `LONG_IS_QUAD` configure result LP64-conditional, preventing PPC32 quad formatting from being truncated through `unsigned long`.
- PR #372 — `svk-13`: reviewed unchanged; Snow's versioned-Perl wrapper passes `RC_CFLAGS` as `ARCHFLAGS` to all bundled distributions, matching accepted `perl-63` extension architecture handling and the Leopard PPC32 predecessor.
- PR #373 — `swig-4`: reviewed unchanged; the same source release spans PowerPC Leopard through Snow, inherits XBS `RC_ARCHS` via `Common.make`, and retains Darwin PowerPC recognition with no CPU/endian selectors in the compiler implementation.
- PR #374 — `syslog-100.2`: reviewed unchanged; BSDCommon propagates `RC_ARCHS`, component source contains no CPU/endian selectors, and ASL store IDs use Libc conversions with an explicit big-endian path.
- PR #375 — `system_cmds-498.2`: reviewed unchanged; all 43 Makefiles inherit BSDCommon, and multiple utilities retain explicit PPC/PPC64 source paths with direct Leopard PPC32 precedent.
- PR #376 — `system_config-50.1`: accepts the architecture-neutral MacOSX boot-plist payload unchanged while explicitly excluding the separate x86_64 AppleTV target and avoiding invented PowerPC boot-plist semantics.
- PR #377 — `tcl-87`: independently accepts the existing #119 cumulative Tcl state; the sole pristine-to-active path delta remains the five `ReleaseUniversal` architecture restorations to the explicit `i386 x86_64 ppc ppc64` set already declared by their CFLAGS.
- PR #379 — `tcp_wrappers-19`: reviewed unchanged; XBS propagates `RC_ARCHS` through the selected `macos` build, the built IPv4 net/mask path keeps one network-byte-order representation, and no CPU/endian implementation selector was found.
- PR #381 — `tcpdump-28`: independently accepts the existing #260 PowerPC packet-alignment correction; the sole differing leaf remains `tcpdump/config.h`, where the guarded `LBL_ALIGN` definition selects the bundled safe unaligned extractors.
- PR #383 — `tcsh-63.2`: reviewed unchanged; GNU/XBS propagates `RC_ARCHS`, Apple's OS X host table explicitly retains `__ppc__` as `powermac`/`powerpc`, and the bundled Autoconf/wait paths retain PowerPC and endian-generic handling.
- PR #385 — `texi2html-5`: reviewed unchanged; the exact same source release spans Leopard through Snow, the extracted payload contains no native source, and the installed program is a configured Perl script with no CPU-specific implementation path.
- PR #387 — `texinfo-17.1`: reviewed unchanged with archive provenance made explicit; the Apple package's stored GNU 4.8 archive differs from the plist-declared upstream MD5 only by an architecture-neutral `info/info.c` error-exit change, while Darwin/Autoconf retains PowerPC discovery and XBS propagates `RC_ARCHS`.
- PR #389 — `text_cmds-71`: reviewed unchanged; all built command subprojects inherit BSDCommon/XBS architecture flags, and `sort` explicitly builds with its checked-in `WORDS_BIGENDIAN 1` configuration, which is correct for PowerPC.
- PR #391 — `tidy-15.3.6`: reviewed unchanged; XBS propagates architecture flags, library/header/dylib paths retain full inherited CFLAGS, command-only EXECFLAGS deliberately strip both `ppc64` and `x86_64`, and the Mac OS X source path is CPU-neutral.
- PR #393 — `top-67`: independently accepts the existing #113 project-level PowerPC architecture restoration; `libtop` inherits the corrected project `ARCHS = ppc`, while the executable target retains host-native `$(NATIVE_ARCH)` behavior and the source explicitly handles PowerPC/PowerPC64 process types.
- PR #395 — `usertemplate-71`: reviewed unchanged; the component is an install-only user-template asset payload with no native source, compiler invocation or architecture selector, so no PowerPC source mutation is required.
- PR #397 — `uucp-11`: reviewed unchanged; GNU/XBS propagates `RC_ARCHS`, the i386 checksum assembly has a generic C fallback selected on PowerPC, and the protocol's little-endian wire values are encoded explicitly byte-by-byte.
- PR #399 — `vim-44`: restores the sole Xcode project architecture selector from Snow's Intel-only standard 32/64 set to PPC32; both `vim` and `xxd` inherit that project setting, while the bundled configure/aap/install paths independently retain explicit PowerPC support.
- PR #401 — `webdavfs-293.2`: independently accepts the existing #146 NetFS/plugin PPC64 restoration; the sole project delta remains the four scoped `WebDAVPlugin` / `webdavlib` PPC64 architecture-set widenings, with legacy WebDAV targets unchanged.

- PR #404 — `wxWidgets-13`: reviewed unchanged. The Snow wrapper propagates XBS architecture flags into wxWidgets and wxPython native builds; Apple's fix set explicitly handles PPC/PPC64, endianness and LP64 width selection while avoiding an Intel-only target boundary.
- PR #407 — `xar-36.2`: reviewed unchanged with PPC32 build-policy scope; Snow retains `ppc` in the Xcode architecture set, the implementation recognizes PPC/PPC64 and byte-swaps opposite-endian Mach-O metadata, and no unsupported PPC64 product target is invented.
- PR #410 — `xelf-1`: reviewed unchanged; the exact same release spans PowerPC Leopard through Snow, XBS supplies the build architectures, and post-install policy removes `ppc64` and `x86_64` symmetrically so the historical flex command remains a PPC32/i386 tool rather than an Intel-only one.

- PR #412 — `zip-11.1`: reviewed unchanged against Apple's exact tag tree. XBS `RC_CFLAGS` remains the selected zip/unzip architecture path; the audit also opens and pins the exact published source archives, records the stale Zip 2.32 README metadata, and verifies the effective Zip 3.0 source authority without executing it.

- PR #414 — `zlib-23.4`: independently accepts the historical #111 PPC32 restoration as an intermediate cumulative stage.
- PR #417 — `zlib-23.4`: completes that source/build-policy restoration by preserving Snow's explicit 32/64 library intent as `ppc ppc64`; Leopard `zlib-18` supplies direct PPC64 product precedent, ARM-optimized sources remain architecture-guarded, and the sole pristine-to-active leaf remains the Xcode project.
- PR #419 — `zsh-53`: restores an ABI-consistent PPC32 GNU/XBS build policy with `override RC_ARCHS := ppc i386`. Snow's wrapper performs one configure pass for all requested slices while zsh generates width-sensitive `config.h` results; Leopard's shipped `ppc i386` pair provides the same-width PowerPC precedent. PPC64 zsh is not claimed.

- PR #479 — `configd-293.8`: closes the accepted 23-target PPC32 desktop dependency/source boundary without changing the active component tree; PPP headers/MIG close against active `ppp-412.5`, the remaining source dependencies are classified, Snow SDK private-framework interfaces are explicitly bounded, and a full native PPC32 target gate is added to the aggregate qualification suite.

- PR #481 — `AppleiSubEngine`: classifies the published-header-only iSub service as an optional unavailable/proprietary runtime-provider boundary rather than a missing base-system source dependency. AppleOnboardAudio discovers it dynamically and continues without it; no replacement implementation, native build, USB/audio runtime, or hardware support is claimed.

- PR #483 / #484 — `SpamAssassin-144.2`: closes the required Perl source-dependency graph against accepted `perl-63` and exact Snow `CPAN-27` (`Digest-SHA1-2.11`, `HTML-Parser-3.59`, `Net-DNS-0.65`). Review confirmed CPAN-27 already propagates `RC_ARCHS` through exported `RC_CFLAGS`, so no CPAN source patch was justified. #484 corrects the focused regression guard only; native compile/link/module-load/runtime qualification remains separate.

- PR #486 / #487 — `autofs-154`: closes the direct framework/source dependency boundary without changing autofs implementation source. CoreFoundation, DirectoryService and SystemConfiguration have represented Snow source producers; `NetFS.framework` is explicitly bounded as a Snow SDK/runtime closed-framework interface rather than a missing OSS project. A native PPC build gate is added to the aggregate suite. #487 corrects the focused regression guard only; no native/runtime result is claimed.

- PR #489 — `Apple16X50Serial-24`: closes the accepted PowerPC core target's source-facing IOPCI/IOSerial/xnu dependency graph without changing driver implementation source. The declared IOPCI >= 2.5 and IOSerial >= 10.0.2 floors are satisfied by canonical Snow IOPCIFamily 2.6.5 and IOSerialFamily 10.0.3; the consumed interfaces are present. The separate ACPI target remains outside the core dependency, and a bounded native PPC build gate is added to the aggregate suite. No native/runtime result is claimed.

- PR #491 — `IOATAPIProtocolTransport-251.0.1`: closes the open-source transport/logger dependency path against canonical Snow `IOATAFamily-251.0.1`, `xnu-1504.15.3` and `libutil-21`; `reexec_to_match_kernel` and `sys/kdebug.h` are represented. The required IOSCSI architecture-model provider/private headers are explicitly classified as a closed Snow SDK/runtime interface because no IOSCSIArchitectureModelFamily project appears in Apple's 10.6.8 OSS release inventory. A parent-target native PPC gate exercises both the KEXT and dependent logger build paths; no native/runtime result is claimed.

- PR #493 — standalone `USBTracer`: closes the source-facing dependency graph against canonical Snow `IOUSBFamily-424.4.1`, `IOKitUser-514.16.50`, `xnu-1504.15.3` and `libutil-21`. The private System.framework header surface is explicitly bounded to the installed Snow SDK/runtime interface. The native gate is build-only and never executes the tracer or mutates kdebug/USB debug state. No native/runtime result is claimed.

- PR #496 — `IOATAFamily-251.0.1`: closes the previously recorded downstream transport boundary by proving the accepted family exports the concrete `IOATADevice` provider consumed by accepted `IOATAPIProtocolTransport-251.0.1`, whose declared IOATAFamily floor is `1.4.8f1` versus the canonical producer's `2.5.1`. The existing closed IOSCSI boundary from PR #491 is preserved. A chained native PPC build gate now builds/inspects IOATAFamily before invoking the accepted downstream IOATAPI gate; no native/runtime/storage/hardware result is claimed.

- PR #495 — `AppleRAID-4.0.6`: closes the KEXT/user-library source graph against canonical `IOStorageFamily-116.1.41`, `CF-550.43`, `IOKitUser-514.16.50` and `xnu-1504.15.3`; `MediaKit.framework` is explicitly bounded to the `artest` diagnostic target as a closed Snow SDK/runtime framework. The aggregate native PPC gate builds/inspects the KEXT, static library and diagnostic without runtime mutation.
- PR #496 — `IOATAFamily-251.0.1`: closes the producer→consumer boundary into accepted `IOATAPIProtocolTransport-251.0.1`. The native PPC gate builds/inspects `IOATAFamily.kext` and then chains into the existing IOATAPI transport/logger gate; the previously recorded closed IOSCSI provider boundary remains unchanged.

**Ordered Apple 10.6.8 manifest source reconciliation is complete through `zsh-53`.** The active source objective now continues through separately sourced dependency/donor closure, unresolved target/provider boundaries, and later build/link/hardware validation stages.

**Snow PPC compatibility-symbol correction:** the active
`src/powerpc/xnu-1504.15.3/config/Makefile` now restores
`SUPPORT_SYSTEM60_KEXT = 1` for `ARCH_CONFIG=PPC`. Snow retained
`System6.0.ppc.exports` but stopped building that symbol set after dropping
PPC; Leopard built the same compatibility family without that architecture
exclusion. The restored set supplies canonical PowerPC dependencies already
present in AppleCuda/AppleMacRiscPCI and legacy platform-expert symbols required
by ApplePMU. Official release snapshots remain unchanged. No kernel/KEXT link
or runtime result is claimed. See
`docs/provenance/xnu-1504.15.3-system60-ppc-restore.md`.

**Current provider-closure frontier:** ApplePMU native qualification. Historical
Apple xnu-1.1 implementation source is pinned, and the later Snow/Leopard
client ABI is source-closed across IOI2CFamily, AppleI2C, IOGraphics, MacRISC4,
Snow XNU, PowerManagement, accepted MacRISC2, PC Card eject and the accepted
external PMU-backed ADB consumer.
A bounded Snow-compatible provider adaptation is now materialized outside the
active tree at
`historical/reconstructions/ApplePMU-snow-adapter/`. It bridges the pinned
Apple-origin transport to the mapped later client ABI, including `IOPMU`,
payload-stripped interrupt dispatch, sleep/reset commands, the reconstructed
PowerMac `0x7D + WOOF + selector` speed transaction, and the PMU unsolicited
interrupt bracket around Snow's processor-speed-change sleep. It remains a
non-active reconstruction candidate. The generic Snow user-client compatibility
layer is represented from Apple's published AppleCuda behavior: root-only PMU
cookie `0x0101BEEF`, legacy AutoWake/AutoPower redirects, root-domain
SleepNow, FileServer restart-on-power-loss, and typed `WakeOnRing` OSData
handling that deliberately returns `kIOReturnUnsupported` without inferring a
PMU modem-ring protocol. The Snow AutoWakeSeconds hardware path is bounded: relative scheduler seconds
are added to the current PMU RTC and programmed through the absolute `0x80`
wake timer, while zero disables it through `0x82`. Scheduled power-on is now
closed independently from Apple's NewWorld `via-pmu-99` and `via-pmu-2000`
Power Manager plugins: AutoPowerSeconds uses PMU `0x8E` selector `0x00`
plus the four-byte absolute 1904-epoch startup time, while selector `0x02`
disables it. Private AutoWakePriv/AutoPowerPriv endpoints now use those same
distinct hardware paths. Apple's later XNU layout is now also pinned:
the open IOPMUADBController is an external ApplePMU consumer, the historical
PMU NVRAM child is explicitly disabled, and RTC/power-controller/power-source
functionality remains provider-side. The reconstruction no longer creates
internal ADB or NVRAM children. The later provider-side
`IOPMUPwrController` lifecycle is now also reconstructed: it uses Snow's
platform-expert battery count, bounds selectors to Apple's published PMU slots
1 and 2, constructs/attaches/starts/registers the bounded
`ApplePMUPowerSource` children (distinct subclasses of Snow's public `IOPMPowerSource`),
registers the PMU environment callback, publishes the initial external-switch state,
and defers battery refreshes off ApplePMU's transport workloop. Lid transitions,
front-panel presses and low-power conditions are routed through Snow's clamshell,
power-button and power-emergency notifications.
The non-active candidate now also carries an explicit ppc-only
`ApplePMU.xcodeproj` and the pinned ApplePMU personality
(`com.apple.driver.ApplePMU`, `ApplePMU` / `AppleVIADevice` / `pmu`).
Its source phase contains only the five later provider-side components and
excludes the historical ADB/NVRAM children. Linker preflight now retains
`com.apple.kernel.6.0` for the restored Snow PPC compatibility symbols and adds
`com.apple.kpi.private = 8.0` for the controller's direct
`IOPlatformExpert::numBatteriesSupported` dependency; IOKit supplies the
remaining power-source/workloop/root-domain interface surface. The
provider-side source protocol and client-contract surface, including distinct
wake and scheduled-startup timers and explicit unsupported WakeOnRing
compatibility behavior, is now closed at reconstruction level. The remaining
provider-promotion frontier is actual PowerPC compile/link compatibility
validation of this isolated target. A guarded native Darwin 10/PowerPC build
harness is prepared at `tools/native-applepmu-ppc-build.sh`; it builds and
inspects the isolated KEXT but explicitly performs no KEXT load or hardware
test. No native PowerPC build result exists yet. No provider, canonical build, runtime or
hardware acceptance is claimed. See
`docs/provenance/ApplePMU-snow-client-contract.md`,
`docs/provenance/ApplePMU-later-provider-layout.md`,
`docs/provenance/ApplePMU-snow-adapter-candidate.md`,
`docs/provenance/ApplePMU-snow-power-source-candidate.md`,
`docs/provenance/ApplePMU-snow-power-controller-candidate.md`,
`docs/provenance/ApplePMU-snow-build-target-candidate.md`,
`docs/provenance/ApplePMU-newworld-startup-timer-evidence.md`,
`docs/provenance/ApplePMU-native-ppc-build-gate.md`, and
`docs/provenance/ApplePMU-snow-userclient-compat-candidate.md`.

## Validation boundary

The PowerPC source-reconciliation workflow on PowerPC-Darwin.org is **source-only**. Do not infer successful compilation, linking, daemon startup, kernel/KEXT loading, image integration or G4/G5 hardware operation from source audits or repository CI.

Where build or hardware evidence is produced elsewhere, record it separately with exact source revision, toolchain/SDK, machine, binary architecture and observed result.
