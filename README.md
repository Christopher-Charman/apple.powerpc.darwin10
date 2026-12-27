# Snow Leopard 10.6.8 for PowerPC — Darwin 10 source development

Source-development project reconstructing Mac OS X 10.6.8 / Darwin 10 for PowerPC G4 and G5 Macs. The objective is a **reproducible, fully PowerPC-adapted source tree** with reviewable provenance across kernel, userland, libraries, services, build tools and supported drivers, leading to independently tested system builds.

## Current project state

The canonical development branch is [`PowerPC`](../../tree/PowerPC). Source state read back from canonical `PowerPC` at `d7a7fea3b1ecfbc4d782bf3fd6c69324f19c231e` on 27 December 2026. PR #495 closes the accepted `AppleRAID-4.0.6` KEXT/user-library/diagnostic source dependency boundary, explicitly limiting closed `MediaKit.framework` to the `artest` diagnostic target. PR #496 closes the `IOATAFamily-251.0.1` downstream producer/consumer boundary into accepted `IOATAPIProtocolTransport-251.0.1`, with a chained native PPC qualification gate. PR #497 synchronizes those closures, PR #498 reconciles the donor policy and native qualification inventory without changing active source counts, PR #500 corrects the ApplePMU regression harness for the owned Python 3.6 environment, and PR #501 records its verified 10/10 focused regression result, and PR #503 adds structural regression coverage for the isolated ApplePMU project wiring, and PR #505 locks the non-active AppleOnboardAudio Onyx/Toonie native gate and corrects its AppleOnyx stub path regression. ApplePMU remains isolated and non-active pending native Darwin 10 PowerPC compile/link qualification, explicit promotion, and later runtime/hardware validation. The ordered Apple 10.6.8 manifest source-reconciliation sequence remains complete through `zsh-53`; separately sourced dependency/donor closure and build-gated candidate promotion remain active.

| Source measure | Current state |
| --- | ---: |
| Official Apple 10.6.8 baseline projects | **326** |
| Active component directories under `src/powerpc/` | **374** |
| Additional dependency/donor components beyond the 10.6.8 baseline | **48** |
| Baseline trees currently different from pristine 10.6.8 | **176** |
| Baseline trees still byte-identical to pristine 10.6.8 | **150** |
| Explicit component-level PowerPC source-audit records | **79** |
| Provenance documents under `docs/provenance/` | **404** |
| Ordered Apple 10.6.8 manifest source reconciliation | **Complete through `zsh-53`** |
| Remaining source objective | **Dependency/donor closure and build-gated provider/candidate promotion** |

These are **source-state facts, not build or runtime claims**. Completion of the ordered Apple 10.6.8 manifest sequence does **not** mean the full PowerPC source tree is complete: separately published dependencies, historical donor components, unavailable/private interfaces, and target-specific unresolved boundaries still require closure. An unchanged source tree is not considered PowerPC-reviewed merely because it is present. Source acceptance does not imply successful compilation, linking, image integration, boot, or G4/G5 hardware validation. **No compilation is performed on PowerPC-Darwin.org.**

For the authoritative point-in-time detail, see [current source status](docs/CURRENT_SOURCE_STATUS.md) and [working source provenance and coverage](docs/PPC_WORKING_SOURCE_TREE.md).

## Repository map

- [`src/powerpc/`](src/powerpc/) — editable PowerPC working component trees.
- [`src/releases/10.6.8/`](src/releases/10.6.8/) — immutable upstream 10.6.8 release snapshots used for comparison.
- [`docs/provenance/`](docs/provenance/) — component provenance, source-audit and correction records.
- [`docs/CURRENT_SOURCE_STATUS.md`](docs/CURRENT_SOURCE_STATUS.md) — concise current reconciliation state and ordered frontier.
- [`docs/PPC_WORKING_SOURCE_TREE.md`](docs/PPC_WORKING_SOURCE_TREE.md) — working-tree coverage and provenance model.
- [`CONTRIBUTING.md`](../../blob/PowerPC/CONTRIBUTING.md) — contribution and evidence requirements.

The [development-tree contract](../../blob/PowerPC/docs/POWERPC_DEVELOPMENT_TREE.md) defines what belongs in the working tree, and the [Darwin 9–10 source selection policy](../../blob/PowerPC/docs/DARWIN_9_10_SOURCE_POLICY.md) defines how Snow Leopard, Leopard and separately published donor sources are reconciled. The `main` branch is a repository reference/landing branch, not a completed PowerPC-patched distribution.

## What this repository does — and does not — claim

This repository is the source-development and provenance record for the Snow Leopard PowerPC reconstruction. It tracks exact Apple releases, separately sourced dependencies, demonstrated PowerPC corrections, reviewed-unchanged components, and unresolved boundaries.

It is **not** itself a statement that a new bootable 10.6.8 image has been produced from the current branch. Historical/community images and hardware results remain separate evidence until their exact source, build and runtime lineage is reconciled. Readers looking for public test images, installation guidance or machine-specific reports should use the MacRumors community hub linked below.

## Contributing

Contributions from the MacRumors community are welcome. Start with the [contributor guide](../../blob/PowerPC/CONTRIBUTING.md), open a [reproducible issue](../../issues/new/choose), or submit a [Pull Request targeting `PowerPC`](../../pulls). Use the issue forms for PowerPC build/runtime failures and missing Apple OSS sources; use the PR template to record source provenance, patch rationale, PPC toolchain and test evidence. General discussion remains on the [MacRumors development thread](https://forums.macrumors.com/threads/10-6-snow-leopard-powerpc-development.2439769/).

## Community project and historical releases

The [MacRumors Snow Leopard PowerPC WikiPost and testing hub](https://forums.macrumors.com/threads/10-6-snow-leopard-powerpc-development.2439769/) is the community-facing source for public images, installation guidance, hardware reports, historical engineering, developer tools and known issues. Its posts #1–3 distinguish the testing hub, engineering lineage and Xcode/developer-tools work. The [earlier Developer Preview discussion](https://forums.macrumors.com/threads/snow-leopard-on-unsupported-powerpc-macs.2232031/) covers separate preview investigations.

Current community-to-source reconciliation evidence, including the 8 December 2026 B2 source-handoff commitment and the optional TLS/CFNetwork package boundary, is recorded in [Community reconciliation — 8 December 2026](docs/COMMUNITY_RECONCILIATION_20261208.md).

The historical sequence includes the 10A096 and 10A190 Developer Previews, community-modified `10A190_PPC` and 10A222 configurations, reconstructed 10A432/GM systems, intermediate updates and 10.6.8 Alpha releases. **Alpha 5 (A5), published 30 January 2025, remains the common public testing image**, not a certification that this Git branch builds or reproduces that image. Local A5 modifications, graphics variants and historical source-built components must retain separate identities and provenance.

The WikiPost documents selected boot-to-Aqua and hardware-specific graphics results, alongside unresolved or build-specific issues involving networking/DHCP, Finder/DiskImages/notifyd, acceleration/IOSurface, sleep, Security/Authorization, DirectoryService, Spotlight, printing, audio, and allocator performance. Do not generalize a result from one machine, image or donor set to every G4/G5 system.

## Source-tree engineering

The `PowerPC` branch preserves pinned official Apple Darwin 9/10 release inputs and historical donor sources. Its archival 10.6.8 Apple OSS graph contains 353 component gitlinks; that repository-structure count is distinct from the **326 official baseline projects** used for source reconciliation above. **Gitlinks are not patched, checked-out working trees.** Full official release snapshots and manifests support source-level comparison. These inputs are distinct from the future integrated PowerPC-patched output.

For each component:
1. Establish the exact official release member and upstream revision; compare successive Apple releases with the Leopard PowerPC baseline and community modifications.
2. Identify removed PPC/PPC64 paths, build-system exclusions, Mach-O/ABI and big-endian assumptions, kernel/KEXT contracts, framework symbols and cross-component API/IPC changes.
3. Restore or adapt only demonstrated PowerPC-incompatible changes while retaining compatible later security, correctness and interface fixes. Avoid blanket Leopard rollback.
4. Track the **actual complete working component source**. If a PowerPC correction is required, commit the patched source and exact rationale. If the correct outcome is **reviewed unchanged**, retain byte identity to the pinned upstream tree and add explicit provenance plus a regression audit that demonstrates why no PPC source change is required.
5. Validate PPC32 and PPC64 where applicable, linking and dependencies, then test integrated userland, boot and relevant G4/G5 hardware. Record failures and unverified components explicitly.

Source inventory, compatibility probes and historical boot logs are useful evidence, but are **not** proof that all 10.6.8 sources have been patched or that a new bootable release exists.


## Required 10.6.8 source and dependency coverage

The PowerPC development tree must cover **all source projects needed to reconstruct and build the target 10.6.8 PowerPC system**, not merely the members of Apple's public 10.6.8 OSS release manifest. The release manifest is a baseline, not an exhaustive build dependency closure.

Include and pin separately published Apple Developer Tools sources and components from other appropriate Apple OSS releases when the 10.6.8 build requires them; account for DarwinBuild Roots and patches, generated/private headers, SDK interfaces, static build libraries, build-host executables, toolchain stages, BootX and supported PowerPC drivers where redistributable source exists. Distinguish exact 10.6.8 release members, same-era separately released projects, earlier PowerPC-compatible donor implementations, community patches, and unavailable/proprietary inputs. Never silently substitute a different source generation.

For every source project, resolve the transitive **build-time and runtime** dependency graph, including circular/staged header production, and preserve source URL, release/tag/commit, license, architecture, producer/consumer relationships and verification evidence. Source absent from Apple's public 10.6.8 release must not be treated as optional solely for that reason. Source that cannot lawfully be redistributed must be represented by a documented external acquisition/build interface rather than copied into Git.

Keep the original upstream snapshots immutable and perform PowerPC adaptations in complete tracked working component trees. A gitlink, manifest entry, downloaded archive, or passing source inventory check does not satisfy patched-tree integration. See [PowerPC development-tree contract](../../blob/PowerPC/docs/POWERPC_DEVELOPMENT_TREE.md), [source selection policy](../../blob/PowerPC/docs/DARWIN_9_10_SOURCE_POLICY.md), and the [MacRumors developer wiki](https://forums.macrumors.com/threads/10-6-snow-leopard-powerpc-development.2439769/).

## Historical source candidate discovery

Run `python3 tools/discover_missing_release_candidates.py --output /tmp/darwin10-donor-candidates.json` to enumerate projects present in the archived 10.5.x/10.6.x Apple release manifests but absent from the 10.6.8 manifest. This is **candidate discovery only**: entries are not automatically required dependencies, patched source, or validated builds. Separately published Developer Tools, DarwinBuild Roots, generated/private headers, proprietary interfaces and the full producer/consumer dependency closure still require independent reconciliation. Promote a candidate only after establishing its actual 10.6.8 consumer and a compatible pinned source version.

## Build and testing evidence

The [historical source inventory](../../blob/PowerPC/docs/HISTORICAL_RELEASE_SOURCES.md), [source integration record](../../blob/PowerPC/docs/SOURCE_FORK_INTEGRATION.md) and [native PowerPC CI guidance](../../blob/PowerPC/docs/NATIVE_POWERPC_CI.md) provide current starting points. Validate the historical source lock with `python3 tools/verify_historical_sources.py` and official release membership with `python3 tools/verify_release_parity.py` from the `PowerPC` checkout.

For reproducible reports include exact source and image revisions/checksums, machine identifier, CPU/GPU/bus, firmware, boot method, changed components, test commands, logs and observed behavior. Separate **historical result**, **source-only check**, **patched build**, and **hardware-verified result**.

## Experimental software and provenance

Public experimental disk images may damage data or fail to boot. Use a spare disk/partition and backups; do not indiscriminately apply ordinary Apple updates. Follow the WikiPost's restore instructions and hardware-specific cautions. Preserve Apple and third-party licensing and attribution. Do not commit unauthorized proprietary system binaries, private archives or credentials.

This repository is dedicated exclusively to Snow Leopard PowerPC source development, build reproduction and hardware validation.
