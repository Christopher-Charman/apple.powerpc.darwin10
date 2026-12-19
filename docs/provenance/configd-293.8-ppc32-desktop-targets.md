# configd-293.8: explicit PPC32 desktop target policy

## Source and predecessor

Apple's Mac OS X 10.6.8 release manifest selects `configd-293.8`.
Its official annotated tag resolves to commit
`25f60e04c9c8670682689bd52bf0c1a2a866b200` and source tree
`4464e775e1623031a5a749ec1c93a35b9907d32e`. The pristine
`src/releases/10.6.8/configd-293.8/` and initial working tree have that
same tree ID; all 245 file blobs match Apple's tag.

Apple's Mac OS X 10.5.8 release manifest selects the PPC-compatible
`configd-212.2` predecessor, annotated tag commit
`ad966faeeb00588090d7b99acb1f581758853da2`, source tree
`7ad4f6a2cf35c6515958e557710976ae0a5a21c6`. Its Xcode project
explicitly permits `ppc` alongside `i386` in desktop target settings.
The 10.6.8 project omits both `ARCHS` and `VALID_ARCHS` entirely, leaving
architecture selection to the surrounding Xcode environment.

The 10.6.8 source scan found no Intel-only architecture guard in the C/ObjC
implementation. The explicit `__BIG_ENDIAN__` path in
`SCNetworkConfigurationInternal.c` is retained from the predecessor and is
appropriate for PowerPC. The DNS buffer uses network byte order for stored
counts and attributes. No implementation source is changed here.

## Exact correction

Both Debug and Release configurations of all 23 macOS native targets in
`configd.xcodeproj/project.pbxproj` now set `ARCHS = ppc` and
`VALID_ARCHS = ppc`. This covers SystemConfiguration.framework, configd,
its desktop libraries and plug-ins, and the desktop command-line clients.
The distinct Embedded and EmbeddedSimulator targets, project defaults,
release snapshot, and all other source files remain unchanged. The complete
release-to-working-file delta is
`patches/configd-293.8-ppc32-desktop-targets.patch`.

`tests/test_configd_ppc32_desktop_targets.py` checks all 46 desktop target
configurations, exact patch reproduction, complete file-set preservation,
and isolation from embedded configurations. It is run by the dedicated `configd-ppc32-desktop-source`
workflow using Python only.

## Acceptance boundary

This is source-level PPC32 target selection. There has been no compilation,
linking, binary inspection, installation, or hardware/runtime validation.
Private Apple SDK configuration files, external PPP headers, and dependent
frameworks still require separate source and toolchain reconciliation before
build or boot readiness can be claimed.


## Follow-on dependency closure — 19 December 2026

This record preserves the original PPC32 desktop-target acceptance and its
then-open dependency boundary. The follow-on review in
`docs/provenance/configd-293.8-desktop-dependency-closure.md` establishes that:

- the accepted 46 desktop Debug/Release configurations do not consume the
  AppleInternal Aspen or Indigo xcconfig files; those references belong to
  the still-deferred embedded target configurations;
- the PPP headers and MIG definition consumed by SystemConfiguration are
  supplied by exact active Snow `ppp-412.5` source;
- CoreFoundation, IOKit, Security, libedit, libbsm and the dynamically loaded
  AppleTalk framework have active source components in the canonical tree;
- ApplicationServices plus System.framework private headers remain explicit
  Snow SDK compile/link interfaces rather than missing configd implementation
  source.

The active configd tree is `bd7319c67eb751a0c744d2761526664c04461c5f`, with the pristine release tree `4464e775e1623031a5a749ec1c93a35b9907d32e`;
no source mutation is introduced by the dependency closure. Native PPC32
compile/link qualification of all 23 accepted desktop targets remains a
separate gate.
