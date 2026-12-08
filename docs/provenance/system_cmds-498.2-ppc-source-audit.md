# system_cmds-498.2: reviewed unchanged PowerPC Snow source

Acceptance base: canonical `PowerPC` commit
`87f71c034757b2baa4bd25e42e9e0c22a74c6d6f`, immediately after merged
PR #374.

Apple's active and pristine 10.6.8 `system_cmds-498.2` trees are
byte-identical at `6a688063697971a76ec548a7d898d66bba6f5499`.

Snow's sequence is `system_cmds-496` for 10.6–10.6.2,
`system_cmds-498.0.10` for 10.6.3, and `system_cmds-498.2` from 10.6.4
through 10.6.8.

## Build architecture path

The source contains 43 Makefiles. The top-level project and every component
Makefile use `CoreOS/ReleaseControl/BSDCommon.make`; none hard-codes an
Intel-only `ARCHS`, `VALID_ARCHS`, `-arch i386`, or `-arch x86_64`
selection.

The accepted `CoreOSMakefiles-63` path propagates `RC_ARCHS` through
recursive builds and derives compiler/linker `-arch` flags from it.

The only component-specific architecture injection is the established MIG
pattern in `dp_notify_lib` and `dynamic_pager.tproj`:
`Extra_MIG_Flags = -arch $(firstword $(RC_ARCHS))`. In a single-arch
PowerPC reconstruction that selects `ppc`.

## Explicit PowerPC source paths

This source is not merely architecture-neutral. It retains deliberate PowerPC
support in multiple user-visible tools:

- `arch` recognizes both `ppc` and `ppc64` Mach CPU types.
- `fs_usage` searches both PowerPC dyld shared-cache maps and has PPC
  handling for reassembling 64-bit offsets from trace arguments.
- `vm_stat` has a PPC-specific path because the relevant
  `vm_statistics` counters remain 32-bit on PPC.
- `getconf` maps compiler `__ppc__` to the FreeBSD-style
  `__powerpc__` name used by its programming-environment table.
- `latency` keeps the decrementer controls on non-i386 systems.
- `login` selects `PPC_THREAD_STATE64` when configuring ReportCrash
  exception state on `__ppc__`.

The `login` choice is historical Apple behavior, not a Snow x86 conversion:
Apple's public `system_cmds-431` Leopard source contains the same
`__ppc__ -> PPC_THREAD_STATE64` branch. Its `fs_usage` source likewise
contains both PPC/PPC64 shared-cache paths and PPC offset reconstruction, and
its `arch` source names both PowerPC CPU types.

## Historical PowerPC boundary

The Darwin 9A581 manifest records global `RC_ARCHS = "ppc i386"` and
`system_cmds = { ... version = 431; }` with no project-specific
architecture override. The public Leopard source therefore independently
confirms that the same source family was built as PPC32 while already
carrying the PowerPC-specific branches above.

## Acceptance

Mutation: **none**. The exact final Snow source is accepted unchanged for the
PowerPC working tree.

This is static source/build-policy validation only. It does not claim
successful compilation or runtime validation of privileged/accounting,
Mach tracing, login, paging, NVRAM, sysctl, architecture dispatch, or the
other system utilities. No compilation is performed on powerpc-darwin.org.
