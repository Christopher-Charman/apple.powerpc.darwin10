# Snow Leopard 10.6.8 superproject dependency frontier

## Authority and counting boundary

Apple's archived Darwin 10.6.8 source superproject under `src/apple-darwin-10.6.8/` pins **353 component gitlinks**. The official Mac OS X 10.6.8 shipping source manifest under `source-releases/10.6.8.json` contains **326 projects**. The exact set difference is therefore **27 Apple-pinned superproject-only projects**.

A superproject gitlink proves the Apple-selected source revision but is not, by itself, an active working source tree. Canonical dependency closure requires the selected project to be materialized under `src/powerpc/`, its exact upstream identity/provenance pinned, its PowerPC compatibility boundary reviewed, and a regression guard added. An unchanged exact tree is a valid outcome when no demonstrated PowerPC correction is required.

Measured from canonical `PowerPC` commit `2f47085a6a444dad8bf39f7c2eb0843a31734d45` on 13 December 2026:

- superproject-only projects: **27**
- active/materialized: **6**
- pending active-tree materialization/reconciliation: **21**

## Active exact-source dependencies

| Superproject project | Active working source | State |
| --- | --- | --- |
| `IOI2CFamily` | `src/powerpc/IOI2CFamily-111.0.2/` | exact Apple 10.6.8 superproject source; source-reviewed |
| `project_makefiles` | `src/powerpc/project_makefiles-126/` | exact Apple pin; reviewed unchanged in PR #421 |
| `pbx_jamfiles` | `src/powerpc/pbx_jamfiles-874/` | exact Apple pin; reviewed unchanged in PR #423 |
| `Libcompat` | `src/powerpc/Libcompat-14.1/` | exact Apple pin; reviewed unchanged in PR #424 |
| `configd_plugins` | `src/powerpc/configd_plugins-75/` | exact Apple pin; reviewed unchanged in PR #425 |
| `Libcurses` | `src/powerpc/Libcurses-24/` | exact Apple pin; reviewed unchanged in PR #426 |

## Pending superproject-only projects

The following 21 Apple-pinned projects remain outside the active `src/powerpc/` working tree and require source identity, consumer/dependency and PowerPC review before promotion:

1. `SecurityNssAsn1`
2. `SecurityNssPkcs12`
3. `SecurityNssSmime`
4. `TwistedWords`
5. `TwistedXish`
6. `apache1`
7. `apache2`
8. `apache_mod_dav`
9. `apache_mod_perl1`
10. `apache_mod_php4`
11. `apache_mod_rendezvous_apple`
12. `apache_mod_ssl`
13. `bsdmanpages`
14. `gcc_42`
15. `gcc_legacy`
16. `gcc_os`
17. `gcc_os_35`
18. `gccfast`
19. `gdbforcw`
20. `libstdcxx_SUPanWheat`
21. `old_ncurses`

This list is an exact superproject-set difference, not an assertion that every project builds into the target runtime image. Build-host tools, static libraries, staged compiler components and runtime payloads have different consumer roles that must remain explicit during reconciliation.

## Scope boundary

This dependency frontier serves the canonical objective of rebuilding the official Snow Leopard base system. It does not use A5/Beta images or modern MacPorts compatibility work as source authority. Community changes can become separately attributed evidence or source inputs only after their source generation, provenance, consumer and compatibility boundary are established.

Historical donors and unavailable/private interfaces are tracked separately from this 27-project Apple-superproject set. In particular, historical ApplePMU source recovered from `xnu-1.1` is donor/interface evidence and does not currently constitute an accepted active Snow-compatible ApplePMU provider.

## Build-validation boundary

These are source-state facts. They do not establish compilation, linking, installability, boot or G4/G5 runtime behavior. No compilation is performed on PowerPC-Darwin.org. Once canonical source/dependency closure is sufficiently complete, reproducible PowerPC builds and hardware tests should be performed on owner-controlled PowerPC systems attached to the homelab network, with exact source revision, toolchain/SDK and machine evidence recorded separately.
