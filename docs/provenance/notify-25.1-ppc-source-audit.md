# notify-25.1: reviewed unchanged PowerPC source

Apple's annotated `notify-25.1` tag object is
`606ac4c5898ce1446bd2307116e1667ea2002998` and resolves to commit
`38b8d03a28694293d4aa6f0cf1ca9e994f082320`.

The exact 10.6.8 release and active PowerPC trees are identical at
`11e89af8448d664497294015b8f128878b16b4de`.

## Snow release progression

- 10.6–10.6.2: `notify-23`
- 10.6.3: `notify-25`
- 10.6.4–10.6.8: `notify-25.1`

The final `notify-25 → notify-25.1` update is one repository commit ahead
of `374e228d884f7c76d2c2ff4b9a2e798c7575bb23` and changes only
`notifyd.tproj/notify_proc.c`. It expands service/session handling but does
not alter state widths, byte-order policy, MIG architecture selection, or
component build architecture.

## Architecture propagation

The top-level Makefile
(`5bad131397cd04f5c22162c3e20bf8c5c1e9290f`) and both subproject
Makefiles use Apple's `BSDCommon.make`.

The exact Snow build makefiles establish the architecture path:

- `BSDCommon.make`
  (`03c21ffda1178da6bf729a5ccb5c371a16805f61`) includes
  `ReleaseControl/Common.make` and forwards
  `RC_ARCHS="$(RC_ARCHS)"` when recursing into subprojects;
- `Common.make`
  (`0c5fda20e757bd6ca92d9d7487a0356bd59dbcd8`) includes
  `Standard/Standard.make` and derives
  `CC_Archs = $(RC_ARCHS:%=-arch %)`;
- `Standard/Implicit.make`
  (`c89ad0514415ad0cdb6526633613d492ba72109d`) folds
  `CC_Archs` into compiler CFLAGS.

The notify daemon has one generated-interface detail:
`notifyd.tproj/Makefile`
(`ca0544e722649a75e59498ab74f81ca4709b5766`) sets
`Extra_MIG_Flags = -arch $(firstword $(RC_ARCHS))` when an SDK is present.
That selects a requested XBS architecture for MIG generation; it is not an
Intel-only constant. The resulting generated interface is consumed by the
full architecture-specific C build.

`notifyutil.tproj/Makefile` is
`c31f3bcf515c0f8c55e148b2c0afba31565bb1e6`.

## Width/representation review

Notification state is represented with fixed-width `uint64_t` APIs in the
daemon and utility sources rather than host-sized `long` storage.
Mach communication uses `mach_port_t`. The utility's numeric notification
token path explicitly applies `ntohl` where it consumes network-order
32-bit data.

The final `notify_proc.c` blob
`ffce612bbb042c59b481fe3178c11868be23004a` matches Apple's public
`notify-25.1` tag exactly.

## Acceptance

Mutation: **none**. The exact 10.6.8 Snow source is accepted as the PowerPC
working source for this component.

This is static source/build-policy/interface-width review only. It does not
claim successful compilation, MIG execution, daemon startup, notification
delivery, filesystem watching, or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
