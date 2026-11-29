# dtrace-78: restore the PowerPC Scanalyzer/libdtrace implementation

Target: Apple's exact Snow Leopard 10.6.8 `dtrace-78` source, upstream commit `c8b7c37bb70a599d0f5d4ef7c839eed256dabd1b`, immutable release tree `d527587ed4a94eae4ecce9ad005d5cbeab3b9f20`.

Donor: Apple's Leopard 10.5.8 `dtrace-48.1`, upstream commit `cbd060d9143f5f9164b4d1fc772a900ad3b5342d`, tree `ac78e6fbcb6ea8dd26a0cfb7e86e8a45c61cde73`.

## Gap

The earlier Snow Leopard PowerPC restoration repaired architecture parsing and admitted `ppc` in the DTrace/CTF project configurations. That was necessary but not sufficient.

Snow Leopard `dtrace-78` contains only `libdtrace/dt_isadep_x86.c`. The PowerPC ISA-dependent implementation present in Leopard, `libdtrace/dt_isadep_ppc.c`, was removed together with its Scanalyzer instruction-analysis subsystem and the `libscanalyzer.a` Xcode target.

The inconsistency remained visible in the Snow Leopard project itself: the `libdtrace` Debug and Release configurations still provide PPC-specific linker flags containing `-lscanalyzer`, but no Scanalyzer product or target existed. A PPC build could therefore be architecture-selected while lacking the implementation required by libdtrace PID/fasttrap probe construction.

## Apple donor closure

The restoration copies the following files byte-for-byte from Apple's `dtrace-48.1` tag:

- `libdtrace/dt_isadep_ppc.c`
- `scripts/regs_ppc.d`
- `Scanalyzer/core.c`, `core.h`
- `Scanalyzer/decode.c`, `decode.h`
- `Scanalyzer/execute.c`
- `Scanalyzer/misc.c`, `misc.h`
- `Scanalyzer/ppcinsts.h`
- `Scanalyzer/Scanalyzer.c`, `Scanalyzer.h`
- `Scanalyzer/sprs.h`
- `Scanalyzer/sym.c`, `sym.h`

Every working-tree donor blob is pinned in `patches/dtrace-78-ppc-scanalyzer.json` and is byte-identical to the official Apple donor blob.

Leopard also installed `scripts/regs_ppc.d` into `/usr/lib/dtrace` alongside the generic `regs.d`; the common deployment shell phase then renamed `regs.d` to `regs_x86_64.d`. Snow Leopard retained that x86 rename phase but removed the PowerPC register library. The restoration therefore reinstates Apple's `regs_ppc.d` file and its original PBX file/build references in the scripts group and `/usr/lib/dtrace` CopyFiles phase.

The donor implementation is explicitly guarded for `__ppc__ || __ppc64__` and supplies the missing `dt_pid_create_entry_probe`, return-probe, offset-probe and glob-offset-probe ISA logic. It uses Scanalyzer to identify safe PowerPC instructions and reservation regions.

## Xcode restoration

The Snow Leopard Xcode project receives the exact non-colliding Leopard PBX objects for:

- the Scanalyzer source/header file references;
- `libscanalyzer.a` product, group, headers/sources/framework phases and native target;
- the Debug/Release target configurations;
- `dt_isadep_ppc.c` file/build references and its membership in the actual libdtrace Sources phase;
- `regs_ppc.d` file/build references and its `/usr/lib/dtrace` CopyFiles membership;
- the `libscanalyzer.a` target proxy and libdtrace target dependency.

Those objects retain Apple's Leopard target settings: `ARCHS = ppc` and `VALID_ARCHS = "ppc64 ppc7400 ppc970 ppc"`. The actual Scanalyzer target remains PPC32 as Apple configured it; the wider valid-architecture list is not treated as proof that Snow Leopard libdtrace is ready for a PPC64 build.

The existing Snow Leopard `OTHER_LDFLAGS[arch=ppc]` entries already contain `-lscanalyzer`, so no new linker policy was invented.

## Scope boundary

This closes the missing **PPC32 libdtrace ISA implementation** behind the already-restored Snow Leopard PPC project selection. It does not widen `libdtrace` to PPC64: Apple's Leopard core libdtrace target itself remained a PPC32/i386 target, despite its architecture parser and donor ISA source recognizing PPC64.

The immutable 10.6.8 release snapshot remains unchanged. No compilation, linking, kernel tracing, PID probing, or hardware validation is performed on PowerPC-Darwin.org.

Exact source delta: `patches/dtrace-78-ppc-scanalyzer.patch`.
Machine-readable donor/provenance pins: `patches/dtrace-78-ppc-scanalyzer.json`.
Regression guard: `tests/test_dtrace_ppc_scanalyzer.py`.
