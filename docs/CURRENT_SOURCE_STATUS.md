# Current PowerPC source status

This page is the concise, point-in-time source-reconciliation status for the canonical `PowerPC` branch. Detailed component evidence lives under [`docs/provenance/`](provenance/); the working-tree contract is documented in [`POWERPC_DEVELOPMENT_TREE.md`](POWERPC_DEVELOPMENT_TREE.md).

**Measured at canonical commit `89a01296223c59f2bcdc231bf40fa87da12cf046` on 8 December 2026.**

| Measure | Current value |
| --- | ---: |
| Official Apple 10.6.8 baseline projects | 326 |
| Active `src/powerpc/` component directories | 367 |
| Separately sourced active PowerPC/dependency components beyond the 10.6.8 baseline | 41 |
| Baseline component trees currently different from pristine 10.6.8 | 166 |
| Baseline component trees currently byte-identical to pristine 10.6.8 | 160 |
| Component-level `*-ppc-source-audit.md` records | 41 |
| Matching source-audit regression tests | 41 |
| Total provenance documents under `docs/provenance/` | 322 |

These counts describe source state only. They are not a count of successfully compiled, linked, booted or hardware-validated components.

## Acceptance states

A component in `src/powerpc/` can be in one of several distinct states:

- **Pristine comparison only:** present because the complete 10.6.8 baseline is tracked, but not yet source-accepted for PowerPC.
- **Reviewed unchanged:** the active tree remains byte-identical to the pinned Apple source because source/build-policy/ABI/endian review found no demonstrated PowerPC correction to make. Acceptance requires explicit provenance and a regression test that locks the reviewed boundary.
- **PowerPC-adapted:** the active tree differs from pristine because a demonstrated incompatibility has been restored or adapted. The exact diff, rationale and provenance must remain reviewable.
- **Separately sourced dependency/donor:** required source that is not an official 10.6.8 manifest member is tracked with its own provenance class and compatibility boundary.
- **Unaccepted or unresolved:** source may be present for comparison, but missing dependencies, private interfaces, incomplete targets or unverified compatibility prevent source acceptance.

A source-accepted component is still not equivalent to a built or runtime-accepted component.

## Current reconciliation frontier

The latest merged source-audit wave is:

- PR #333 — `python-44.2`: accepted unchanged; Python 2.6 retains the selected universal architecture set while Python 2.5 deliberately preserves its 32-bit compatibility boundary.
- PR #334 — `python23-18`: accepted unchanged; Apple’s generated configuration is slice-aware for LP64 sizes and big-endian PowerPC.
- PR #335 — `python_dateutil-2`: accepted unchanged; the packaged distribution is pure Python with no native extension source.

The next unreconciled 10.6.8 manifest component after this frontier is `python_modules-23`.

## Validation boundary

The PowerPC source-reconciliation workflow on PowerPC-Darwin.org is **source-only**. Do not infer successful compilation, linking, daemon startup, kernel/KEXT loading, image integration or G4/G5 hardware operation from source audits or repository CI.

Where build or hardware evidence is produced elsewhere, record it separately with exact source revision, toolchain/SDK, machine, binary architecture and observed result.
