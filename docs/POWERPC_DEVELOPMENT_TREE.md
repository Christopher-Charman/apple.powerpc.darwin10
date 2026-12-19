# PowerPC development tree contract

The `PowerPC` branch is the canonical, evolving PowerPC Darwin 10 source development tree. `main` remains a reference branch. This supersedes any description of `PowerPC` as a source-import-only review branch.

## Source layout and integration

- `src/releases/`, `historical-vendored/` and `source-releases/` are immutable, provenance-preserving upstream comparison inputs, not the patched development output.
- `src/apple-darwin-10.6.8/` contains pinned Apple component gitlinks; a gitlink is not an in-repository patch or a checked-out source file.
- Integrate PowerPC modifications into full, tracked working component trees, with their upstream version, provenance, dependencies, license and patch rationale retained. Do not treat a manifest, patch catalogue, build probe, or submodule pointer as a substitute for a patched source tree.
- Analyse successive official Apple Darwin 9/10 releases at file and semantic levels. Identify removed PPC/PPC64 code, architecture-specific compiler/build restrictions, ABI and endianness assumptions, Mach-O/loader changes, kernel and driver dependencies, and cross-component API/IPC changes.
- Revert only incompatibilities proven by source comparison and bounded tests. Preserve compatible security, correctness and API updates. A blanket rollback to Leopard is not acceptable.
- Reconcile the historical Snow Leopard PowerPC development work and donor changes with official release-specific source; retain attribution and do not import unauthorized proprietary binaries.
- Prefer a complete, reproducible PowerPC-patched 10.6.8 component graph, including kernel, userland, libraries, services, build tools and supported drivers. Record unpatched or unverified components explicitly rather than claiming completeness.

## Acceptance

A component is **source-accepted** only when its complete working source is tracked on `PowerPC`, its upstream reference is pinned, provenance is recorded, and the PowerPC compatibility boundary is explicit. Two source-level outcomes are valid: **reviewed unchanged**, where the active tree remains byte-identical to upstream and a source audit/regression test demonstrates that no PPC correction is required; and **PowerPC-adapted**, where the exact working-tree diff and rationale restore a demonstrated incompatibility. Presence in `src/powerpc/` alone is not acceptance. Source acceptance does not imply build or runtime acceptance. PPC32/PPC64 compilation, ABI/linking checks, integrated image validation and relevant G4/G5 runtime tests remain separate stages, and system completion still requires a reproducible full build plus hardware boot/userland verification. Existing historical Aqua boots and A5 evidence remain historical evidence, not a new build certificate.

### Focused merge-gate discipline

For a focused component mutation, generic branch-protection checks are necessary
but are not sufficient when the pull request also triggers a component-specific
regression workflow that directly exercises the changed acceptance boundary.
Do not enable auto-merge until every such targeted regression has completed
successfully. A failing targeted component workflow is an acceptance defect
even if GitHub does not classify that workflow as a required status check;
repair it before merge. Documentation-only status synchronization that does not
trigger a relevant component-specific acceptance workflow may continue through
the repository's normal required gates.

## Current measured source state

The concise live metrics and reconciliation frontier are maintained in [`CURRENT_SOURCE_STATUS.md`](CURRENT_SOURCE_STATUS.md). That page is the preferred status reference; this document defines the durable development-tree contract.

## Baseline recovery

On 2026-11-21 `PowerPC` was fast-forwarded from `d1874f14bc2bf84f54c2a8d606d4ab0eb752ba9e` to `c8581a47125b4c2f885e7026a89f20982da17949` (139 existing commits), restoring the combined integration, release source inventories and qualification tooling. This operation did not itself apply new PowerPC patches to every component. The source integration objective remains active.

## 10.6.8 dependency-closure requirement

The first-party 10.6.8 release manifest is necessary but not sufficient. Build a complete source and dependency graph that includes separately released Apple Developer Tools projects, other era-appropriate Apple OSS releases, DarwinBuild Roots/patches, SDK and generated/private headers, host tools, staged static libraries, BootX and redistributable PowerPC driver sources when required. Traverse transitive build-time and runtime edges; do not exclude a required project because it is missing from the 10.6.8 Apple public branch.

Each component must carry a source provenance class (exact 10.6.8 release member, separately released contemporary source, earlier compatible donor, community modification, or unavailable/proprietary), pinned version/commit, license, consumers/producers, PowerPC adaptation and validation state. Earlier source is a donor only after API/ABI and compatibility review; an absent source is an explicit unresolved dependency, not a silently completed component. Preserve proprietary artifacts outside the public repository and record lawful acquisition boundaries.

Acceptance of a complete development tree requires both **release membership parity** and **dependency closure**, followed by full tracked PowerPC-patched sources, reproducible builds and target hardware verification. Existing release-parity checks alone do not establish dependency closure.
