# dtrace-78: propagate the resolved PowerPC CLI architecture

Target: Apple's exact Snow Leopard 10.6.8 `dtrace-78` source, upstream commit `c8b7c37bb70a599d0f5d4ef7c839eed256dabd1b`, immutable release tree `d527587ed4a94eae4ecce9ad005d5cbeab3b9f20`.

## Gap

The earlier PowerPC architecture restoration taught `arch_for_string()` and `string_for_arch()` about `ppc`/`ppc64`, admitted PPC in the Xcode targets, and restored the missing PPC libdtrace/Scanalyzer implementation.

The CLI still had a separate propagation bug. `main()` initializes `target_arch` to `CPU_TYPE_ANY`, then computes `compiler_arch` as either the explicit `-arch` selection or `current_kernel_arch()` when no `-arch` option is given. That resolved value controls the ILP32/LP64 compiler mode.

Immediately after `dtrace_open()`, however, the CLI passed `string_for_arch(target_arch)` to libdtrace rather than the resolved `compiler_arch`. With the normal implicit-architecture path this becomes `"any"`. `dt_opt_arch()` accepts only i386, x86_64, PowerPC and PowerPC64, so the option is rejected. The call site ignores the error.

This matters beyond bookkeeping: `dt_proc.c` passes `dtp->dt_arch` to `Pcreate()`, and Apple's `Pcreate()` uses that CPU type in `posix_spawnattr_setbinpref_np()` as the preferred executable architecture.

## Correction

The working source changes only `cmd/dtrace_1.c`:

- the usage line now advertises `ppc|ppc64|i386|x86_64`, matching the existing parser/backend architecture set;
- libdtrace receives `string_for_arch(compiler_arch)`, preserving explicit `-arch` selections and correctly propagating the current kernel architecture when the option is omitted.

No architecture parser, D compiler, Scanalyzer, Mach-O byte swapping, target build settings or upstream release source is otherwise changed.

## Verification boundary

The source regression proves the exact two-line release delta, the current-kernel fallback, the PPC/PPC64 parser/backend mappings, and the `dt_arch` -> `Pcreate()` consumer edge.

No compilation, linking, DTrace execution, process spawning, kernel tracing, PID probing, or hardware validation is performed on PowerPC-Darwin.org.

Exact delta: `patches/dtrace-78-ppc-cli-arch.patch`.
Manifest: `patches/dtrace-78-ppc-cli-arch.json`.
Regression: `tests/test_dtrace_ppc_arch.py`.
