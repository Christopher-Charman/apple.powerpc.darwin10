# shell_cmds-149: reviewed unchanged PowerPC Snow source

Apple's annotated `shell_cmds-149` tag object is
`aa38f3a8ffbd21025deaa8a4d117aea3a14040f6` and resolves to commit
`06f86bf966dccc8c9cb8d234a9887e7d8cea333e`.

Every Snow Leopard manifest from 10.6 through 10.6.8 uses
`shell_cmds-149`. The pristine 10.6.8 and active PowerPC trees are
byte-identical at `1b779ff4326820080ae694e1b5a900d8ff750fca`.

## XBS architecture propagation

The suite's top-level `Makefile` and command subprojects use Apple's
`CoreOS/ReleaseControl/BSDCommon.make`. That layer includes
`Common.make`, recurses subprojects with the selected `RC_ARCHS`, and
compiles using the shared `CFLAGS`. `Common.make` derives
`CC_Archs = $(RC_ARCHS:%=-arch %)`; `Standard/Implicit.make` folds those
architecture flags into `CFLAGS`.

Neither the suite wrapper nor the reviewed `uname` and `machine`
subprojects replace the XBS architecture set with an Intel-only list.

Pinned build-policy blobs:

- `CoreOSMakefiles-63/ReleaseControl/BSDCommon.make`:
  `03c21ffda1178da6bf729a5ccb5c371a16805f61`
- `CoreOSMakefiles-63/ReleaseControl/Common.make`:
  `0c5fda20e757bd6ca92d9d7487a0356bd59dbcd8`
- `CoreOSMakefiles-63/Standard/Implicit.make`:
  `c89ad0514415ad0cdb6526633613d492ba72109d`
- suite `Makefile`:
  `0afb832051b6514c1d1fe859c0be4344d213095f`

## PowerPC architecture reporting

The Snow `uname` implementation
(blob `ddca5fdb8412f54d54c1a665e3421bcf4132fb81`) explicitly handles both
PowerPC modes on Apple:

```c
#if defined(__ppc__) || defined(__ppc64__)
        fputs("powerpc", stdout);
```

That is the code path used for `uname -p` / machine architecture reporting.
The `machine` utility
(blob `687eecce9a847057f91322436d3abef414ca2dba`) prints the compile-time
`MACHINE` macro and is also built through `BSDCommon.make` when selected.

The command suite contains no byte-order override requiring a PowerPC source
fork. Its only explicit desktop CPU-family reporting branch is the intended
`uname` mapping above.

## Acceptance

Mutation: **none**. The exact Snow source is accepted as the PowerPC working
source.

This is static source/build-policy/architecture-reporting review only. It
does not claim successful compilation, installation, command execution, shell
behavior, filesystem mutation, or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
