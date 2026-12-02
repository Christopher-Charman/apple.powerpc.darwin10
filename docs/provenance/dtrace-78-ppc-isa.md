# dtrace-78: restore the PowerPC ISA paths

Apple's official 10.6.8 `dtrace-78` is pinned to tag `dtrace-78`, commit `c8b7c37bb70a599d0f5d4ef7c839eed256dabd1b`, release tree `d527587ed4a94eae4ecce9ad005d5cbeab3b9f20`. The pristine `src/releases/10.6.8/dtrace-78` snapshot is unchanged.

Apple's PowerPC-compatible 10.5.8 predecessor is `dtrace-48.1`, commit `cbd060d9143f5f9164b4d1fc772a900ad3b5342d`. Its `darwin_shim.c` handles `SI_ISALIST` for `ppc` and `ppc64`, and its `libdtrace/dt_open.c` gives the D preprocessor the corresponding `__ppc__` or `__ppc64__` definition. The 10.6.8 versions removed both cases and reach `#error Unknown ISA` when selected for PowerPC. The current working tree already admits PPC in the DTrace project and restores the PPC libdtrace ISA implementation, so these are reachable source failures.

The correction restores only those four predecessor cases in the two working files. The PPC64 case precedes PPC to retain the correct result if both compiler macros are defined. Intel paths and other Snow Leopard code stay intact. `libdtrace/dt_link.c` also contains `#error unknown ISA`, but its ELF path is under `#else` of `#if defined(__APPLE__)`; no Darwin PPC change is justified there.

Exact source delta: `patches/dtrace-78-ppc-isa.patch`. Blob pins and rationale: `patches/dtrace-78-ppc-isa.json`. Regression: `tests/test_dtrace_ppc_isa.py`. Source-only checks verify the exact release delta, predecessor cases, and the Apple-only exclusion of the unrelated ELF guard. No compilation, linking, builds, DTrace execution, or hardware tests were performed. PPC64 runtime behavior remains unverified.
