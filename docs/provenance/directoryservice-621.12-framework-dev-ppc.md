# DirectoryService-621.12: restore PPC framework Development architectures

Target: Apple's `DirectoryService-621.12` source, upstream commit `efdac78d65018f461adea259d24fd132c4a5109d`, pristine 10.6.8 tree `f29ae461575b52e3061d6178d9ee34e15cb14acd`.

This working tree already carries the separately documented daemon restoration in `patches/DirectoryService-621.12-daemon-ppc.patch`; the pre-change project blob for this patch is pinned as `9666540ff1e2dca372983af66cf4c2c54f19d4b2`.

The remaining plain `ARCHS_STANDARD_32_64_BIT` selectors on the shipping framework targets are specifically the Development configurations for:

- `API Framework` → `DirectoryService.framework`
- `Core Framework` → `DirectoryServiceCore.framework`

Both configurations retain `VALID_ARCHS` lists containing `ppc` and `ppc64`. The earlier Leopard source lineage (`DirectoryService-514.25`, commit `310ba8e5163716c60b6bc3737c07c441326b5109`) explicitly included PowerPC in these framework build configurations. Snow Leopard's plain 32/64 standard selector therefore narrows the Development build away from that retained PPC validity.

Correction: set only those two Development selectors to `ARCHS = ppc`. Deployment and Default framework configurations are left unchanged because they do not contain the Intel-only override; the already-restored daemon configuration is also untouched. The `membershipTests` target retains its three Intel-standard selectors because it is a test utility, not a shipping framework.

Exact delta: `patches/DirectoryService-621.12-framework-dev-ppc.patch`; provenance manifest: `patches/DirectoryService-621.12-framework-dev-ppc.json`.

`tests/test_directoryservice_framework_ppc_arch.py` verifies the two named configuration blocks select PPC, the remaining plain selectors are confined to `membershipTests`, and the earlier daemon PPC restoration remains present. Source-only validation only; no compilation or runtime DirectoryService testing is performed on PowerPC-Darwin.org.
