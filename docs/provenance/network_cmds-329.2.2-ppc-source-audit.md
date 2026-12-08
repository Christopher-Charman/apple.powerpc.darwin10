# network_cmds-329.2.2: reviewed unchanged PowerPC source

Apple's annotated `network_cmds-329.2.2` tag object is
`c73c85122663506a2ce8bab9832e94c2a9385be8` and resolves to commit
`c5fad2d76cef922d2031d248f9a9a5d9529377c2`.

The exact 10.6.8 release and active PowerPC trees are identical at
`36623dbdff6963ece6defcc0e2b4e3b537f48a7e`.

## Snow release progression

- 10.6–10.6.1: `network_cmds-325`
- 10.6.2: `network_cmds-325.1`
- 10.6.3: `network_cmds-328`
- 10.6.4: `network_cmds-329.2`
- 10.6.5–10.6.6: `network_cmds-329.2.1`
- 10.6.7–10.6.8: `network_cmds-329.2.2`

The 329.2.2 tag is one repository commit ahead of 329.2.1
(`2d134b2648f0dc0b705fc2f769d0286a1811f797`) and changes exactly:

- `netstat.tproj/if.c`
- `netstat.tproj/main.c`
- `network_cmds.xcodeproj/project.pbxproj`
- `ping.tproj/ping.c`

The Xcode-project delta only removes stale inline comments from proxy IDs and
adds project localization metadata. The ping delta adds
`SO_TRAFFIC_CLASS` selection; netstat adds traffic-class supplemental
statistics/options. None changes architecture selection or CPU-family source
routing.

## Multi-target architecture review

The 10.6.8 Xcode project blob is
`ccf6127126a1f1d22cb71052b48fdc280ba0a67d`, matching Apple's public tag.

Native Snow targets include:

`alias`, `arp`, `ifconfig`, `ip6conf`, `ip6fw`, `ipfw`,
`kdumpd`, `natd`, `ndp`, `netstat`, `ping`, `ping6`, `rarpd`,
`route`, `rtadvd`, `rtsol`, `spray`, `traceroute`, and
`traceroute6`.

Static review finds no project/target `ARCHS` or `VALID_ARCHS` override,
and no `__i386__`, `__x86_64__`, `__ppc__`, or `powerpc`
implementation selector. Architectures therefore remain inherited from the
XBS/Xcode invocation. The project retains `GCC_MODEL_TUNING = G5` in the
project build settings, which is consistent with—not a substitute for—the
absence of an Intel-only target boundary.

## Network representation

The command suite consistently converts wire-format values explicitly. Among
the reviewed paths:

- `ping`, `ping6`, and `traceroute6` serialize timestamp fields with
  `htonl` and decode them with `ntohl`;
- `rtadvd` uses `htons`/`htonl` for router-advertisement fields;
- `rarpd` writes Ethernet/ARP protocol fields with `htons`;
- `route`, `ifconfig`, `netstat`, `natd`, and the alias library use
  standard host/network conversions.

The 10.6.8 changed source blobs match Apple:

- `netstat.tproj/if.c`: `881e8aedb4d8b5fb1c80e41c1bcd12330141519a`
- `netstat.tproj/main.c`: `c30de8223c03927172abcaf8d169b055515fa160`
- `ping.tproj/ping.c`: `b0a8f0d877b9dddc6cdc53c933f207876dcec67b`

## Acceptance

Mutation: **none**. The exact 10.6.8 Snow source is accepted as the PowerPC
working source for this component.

This is static source/build-policy/network-representation review only. It
does not claim successful compilation, privileged network command execution,
packet transmission, routing/firewall effects, or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
