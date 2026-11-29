# dyld-132.13: restore the PPC64 libdyld static slice

Target: Snow Leopard 10.6.8 `dyld-132.13`, upstream commit `aa1d7f7a6fb257f393648940bfc32c06fa886458`, release tree `24bbd98dada6742b194fbf0b9f236ce93e80ee69`.

Reference donor: Leopard `dyld-97.1`, commit `038de1519d13a9bd83d8580aa41d84031a754a04`.

## Dependency requirement

Snow's `Libsystem-125.2.11/Makefile` links `-ldyldapis` into every architecture selected by `RC_ARCHS`. The same Makefile already has a PPC64 system-library address contract (`SEG1ADDR_ppc64 = 0xffffffffffff8000`) and builds/links each `RC_ARCHS` independently before lipo assembly.

A restored PPC64 Libsystem therefore requires a matching PPC64 `libdyldapis.a` input; leaving `libdyld` at PPC32 creates an architecture-hole in the dependency graph.

## Source evidence

Snow's `src/dyldAPIsInLibSystem.cpp` is already prepared for this slice:

- `DYLD_SHARED_CACHE_SUPPORT` explicitly includes `__ppc64__`;
- `__LP64__` paths use `mach_header_64` and the correct 64-bit load-command offsets;
- public dyld API forwarding is pointer-width-neutral.

The `dyld_stub_binder.s` member is explicitly guarded to i386/x86_64. It already assembles no binder body for the accepted PPC32 libdyld slice, so adding PPC64 does not introduce a new PowerPC assembler dependency there.

Leopard's libdyld target declared `ppc ppc64 i386 x86_64` as valid architectures, providing historical Apple evidence that the API library was intended to carry a PPC64 slice.

## Restoration

The PowerPC development target is intentionally narrowed to PowerPC architectures:

- Debug: `ARCHS = (ppc, ppc64)`
- Release: `ARCHS = (ppc, ppc64)`

No libdyld implementation source is modified. The exact project delta is recorded in `patches/dyld-132.13-libdyld-ppc64.patch`.
The patch is stored in the repository's canonical unified-diff form (`---`/`+++` headers, without requiring a Git `diff --git` preamble); the source guard validates that format directly.

PPC64 cache parsing is already restored by PR #130. The native `dsc`/`libdsc.a` PPC64 binary slice remains a separate follow-on because it changes a different target contract.

No compilation, linking, installation, Libsystem assembly, or hardware execution is performed on PowerPC-Darwin.org.
