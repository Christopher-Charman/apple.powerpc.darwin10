# libdispatch-84.5.5: restore PPC64 Release slice

Target: Apple's exact `libdispatch-84.5.5` source in the 10.6.8 release inventory, upstream tag commit `72538b442a5112614507196d8d7ef94787f362b6`, pristine source tree `c5b42ddb7f3106cd0cdb7a4a664e5603f1e7cbd2`.

The earlier PowerPC restoration changed Snow Leopard's Intel-only `ARCHS_STANDARD_32_64_BIT` Release selector to `ppc`. That was deliberately conservative and its provenance note left PPC atomic, TLS and runtime behavior for later source review. This change completes that review and widens the Release target to `ppc ppc64`.

## Source review

The libdispatch implementation already contains architecture-generic or explicit non-x86 paths required by PowerPC:

- `src/hw_shims.h` uses GCC `__sync_*` atomics on non-x86 targets and `__sync_synchronize()` for the non-x86 memory barrier.
- `src/semaphore.c` restricts inline x86 lock instructions to i386/x86_64 and uses the generic dispatch atomic operations otherwise.
- `src/internal.h` provides non-x86 crash reporting rather than x86 register-specific assembly.
- `src/os_shims.h` uses direct pthread TSD when the runtime advertises it and falls back to `pthread_setspecific()` / `pthread_getspecific()`.
- `src/time.c` and `src/source.c` have separate non-x86 Mach timebase conversion paths and explicit LP64 arithmetic through `__int128_t` / `__uint128_t`.
- `libclosure-38` consumes `RC_CFLAGS` for its runtime objects and its live Block ABI uses pointer-sized pointers and `unsigned long` descriptor sizes; the apparent long-refcount helper is disabled under `#if 0`.
- The bundled GCC 4.2/libgcc source exposes TI-mode runtime helpers such as `__multi3` and `__udivti3`, matching the LP64 conversion dependency.

No PPC-only source path identified in this review requires an x86 instruction or a 32-bit pointer assumption.

## Restoration

The working Release configuration is therefore:

```
ARCHS = "ppc ppc64";
```

The pristine 10.6.8 snapshot remains unchanged. The earlier `patches/libdispatch-84.5.5-ppc-release.patch` is retained as historical provenance of the initial PPC32 step; the current canonical pristine-to-working architecture delta is `patches/libdispatch-84.5.5-ppc-ppc64-release.patch`.

This establishes source/build eligibility only. No compilation, linking, runtime dispatch testing, or hardware validation is performed on PowerPC-Darwin.org.
