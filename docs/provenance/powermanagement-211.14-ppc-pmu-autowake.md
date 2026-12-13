# PowerManagement-211.14: restore PPC ApplePMU legacy AutoWake/AutoPower path

Target: Apple's exact Snow Leopard 10.6.8 `PowerManagement-211.14` source, upstream commit `79f149793c566fbacc205fca3b74a6f55980bc0f`, immutable release tree `e1c94ddbaaad0a053bb6b290d1bcf9da927f97b7`.

Donor lineage: Apple's Leopard 10.5.8 `PowerManagement-158.10.9`, commit `1f12d5a2611eaa07298edf5cb6bd1bdd72c79367`, tree `7fd3207f0fab458ae53ba1a7c683548fc459a9da`.

This restoration is layered on the current PowerPC working tree after the independent SimonSays PPC project fix. The two source files changed here were still byte-identical to the pristine 10.6.8 release before this branch, so the patch artifact is an exact pristine-to-working delta for those files.

## Removed Snow Leopard seam

Leopard's `pmconfigd` had a PPC-only ApplePMU interest path:

1. `initializeInterestNotifications()` found the `ApplePMU` service and registered a general-interest callback.
2. `PMUInterest()` accepted `kIOPMUMessageLegacyAutoWake` and `kIOPMUMessageLegacyAutoPower`.
3. `AutoWakePMUInterestNotification()` converted the relative PMU delay into a `CFDate` and fed the request into the queued `IOPMSchedulePowerEvent()` API.

Snow Leopard removed those three pieces. However, its source still retained all of the surrounding contract:

- `pmconfigd.c` still declares and releases `pmu_service_ref` inside `initializeInterestNotifications()`;
- `AutoWakeScheduler.h` still declares `AutoWakePMUInterestNotification(natural_t, UInt32)`;
- Snow XNU's `IOPM.h` still defines `kIOPMUMessageLegacyAutoWake` and `kIOPMUMessageLegacyAutoPower`;
- Snow IOKit/PowerManagement still provides `IOPMSchedulePowerEvent`, `kIOPMAutoWake`, and `kIOPMAutoPowerOn`;
- the PowerManagement project-level Development, Deployment and Default configurations include `ppc`, and the Power Management Bundle inherits those configurations.

The removed caller path is therefore compatible with the Snow interfaces already present in the tree.

## Restoration

`pmconfigd.c` now restores, under `#if __ppc__` only:

- the `PMUInterest` callback declaration and implementation;
- `ApplePMU` service lookup;
- `IOServiceAddInterestNotification(... PMUInterest ...)`;
- forwarding of only the two legacy AutoWake/AutoPower PMU messages.

`AutoWakeScheduler.c` now restores the PPC-only `AutoWakePMUInterestNotification` funnel. It ignores zero-delay messages, creates a scheduled date from the relative delay, and converts:

- `kIOPMUMessageLegacyAutoWake` → `kIOPMAutoWake`;
- `kIOPMUMessageLegacyAutoPower` → `kIOPMAutoPowerOn`.

Both feed Snow Leopard's existing queued `IOPMSchedulePowerEvent` implementation.

No Snow root-domain, modern scheduling, battery, display, assertion, sleep/wake UUID, or other PowerManagement logic is reverted.

## Scope

This restores an operational compatibility path for PMU-based PowerPC systems and older clients using the private ApplePMU `setProperties` AutoWake/AutoPower mechanism. It is relevant to older G4-era hardware, but it is **not** treated as proof that all system-sleep or wake behavior is fixed.

Canonical source delta: `patches/PowerManagement-211.14-ppc-pmu-autowake.patch`.
Machine-readable provenance: `patches/PowerManagement-211.14-ppc-pmu-autowake.json`.
Source-only regression guard: `tests/test_powermanagement_ppc_pmu_autowake.py`.

The corresponding provider-side service identity and interest-message contract is
tracked in `docs/provenance/ApplePMU-snow-client-contract.md`; restoring the
userland listener does not by itself establish that provider behavior.

No compilation, installation, sleep/wake execution, PMU hardware access, or machine validation is performed on PowerPC-Darwin.org.
