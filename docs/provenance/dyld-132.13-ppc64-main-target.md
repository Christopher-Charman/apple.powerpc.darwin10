# dyld-132.13: restore the PPC64 main executable target

Target: Apple's exact Snow Leopard 10.6.8 `dyld-132.13` source, upstream commit `aa1d7f7a6fb257f393648940bfc32c06fa886458`, release tree `24bbd98dada6742b194fbf0b9f236ce93e80ee69`.

Reference donor: Apple's last Leopard PowerPC dyld, `dyld-97.1`, commit `038de1519d13a9bd83d8580aa41d84031a754a04`.

## Evidence

Snow did not remove the PPC64 dyld implementation. The 10.6.8 source still contains:

- PPC/PPC64 startup assembly in `src/dyldStartup.s`;
- PPC/PPC64 lazy-binding assembly in `src/stub_binding_helper.s`;
- PPC64 LC_UNIXTHREAD decoding with `ppc_thread_state64_t` in `ImageLoaderMachO.cpp`;
- `CPU_TYPE_POWERPC64` compatibility handling and the `dyld_v1   ppc64` shared-cache magic in `dyld.cpp`;
- PPC64 shared-region and `DYLD_SHARED_CACHE_SUPPORT` selection in `ImageLoader.h`.

The preceding PPC64 shared-cache restoration re-established the cache-builder backend that this runtime path expects.

Snow's Xcode target nevertheless builds only `ppc, i386, x86_64`. Leopard's target supplies the missing PPC64 build contract: base address `0x7fff5fc00000` and `-msoft-float`.

## Snow-specific adaptation

Leopard selected a separate `dyld64.exp` for PPC64/x86_64. Snow no longer uses per-architecture export files: its single `src/dyld.exp` contains the same six externally visible symbols required by the former 64-bit list:

- `_dyld_all_image_infos`
- `_dyld_shared_cache_ranges`
- `_error_string`
- `_dyld_fatal_error`
- `_dyldVersionString`
- `_dyldVersionNumber`

Therefore this restoration keeps Snow's unified export model rather than reintroducing an obsolete Leopard file.

Snow changed exception support to per-architecture `EXCEPTION_LIB_$(CURRENT_ARCH)` values. The repository does not contain a source or slice contract proving that Snow's `/usr/local/lib/dyld/libunwind.a` carries PPC64. Leopard's working PPC64 dyld instead links `-lgcc_eh`, while Snow's dyld project already accepts `-lgcc_eh` through the same exception-library indirection for ARM. Snow's bundled GCC 4.2 PowerPC configuration explicitly restores the `m64`/`ppc64` multilib, includes `libgcc-ppc64.ver`, `ppc64-fp.c`, Darwin unwind support and the PPC64 libgcc runtime. PPC64 is therefore bound to the source-proven `-lgcc_eh` path rather than assuming an unverified libunwind slice.

## Exact target restoration

Both main dyld Debug and Release configurations now:

- include `ppc64` in `ARCHS`;
- define `BASE_ADDRESS_ppc64 = 0x7fff5fc00000`;
- define `EXCEPTION_LIB_ppc64 = "-lgcc_eh"`;
- define `PER_ARCH_CFLAGS_ppc64 = "-msoft-float"`.

No dyld runtime implementation source is changed by this patch. The exact project delta is recorded in `patches/dyld-132.13-ppc64-main-target.patch`.

The earlier shared-cache regression guard is also made progression-safe here: it now validates the recorded #127 patch boundary rather than asserting that the live main dyld target must remain non-PPC64 forever. This preserves #127's historical scope without turning a completed stage into a blocker for the explicitly separate main-target stage.

`libdyld` and `dsc` PPC64 target widening remain separate source decisions. No compilation, linking, installation, shared-cache generation, or hardware execution is performed on PowerPC-Darwin.org.
