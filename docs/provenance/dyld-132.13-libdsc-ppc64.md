# dyld-132.13: restore the PPC64 libdsc static slice

Target: Snow Leopard 10.6.8 `dyld-132.13`, upstream commit `aa1d7f7a6fb257f393648940bfc32c06fa886458`, release tree `24bbd98dada6742b194fbf0b9f236ce93e80ee69`.

Current PowerPC base: `ef2443348c910b2bf6498a5bcb5da384da1d2bab`, after PPC64 shared-cache generation, PPC64 main dyld, PPC64 cache iteration, and PPC64 libdyld closure were accepted.

## Dependency closure

The Xcode project makes `update_dyld_shared_cache` depend explicitly on the `dsc` target whose product is `libdsc.a`. The shared-cache tool can now build PPC64 caches, and the accepted `dsc_iterator.cpp` restoration can parse `dyld_v1   ppc64` through `walkImages<ppc64>()`, but the helper archive target itself still produces only PPC32.

That leaves an architecture hole in the tool dependency graph: a PPC64 cache tool target can require a helper archive that has no PPC64 slice.

## Restoration

Both dsc configurations now select the PowerPC development architectures:

```
ARCHS = (
    ppc,
    ppc64,
);
```

No dsc implementation source is changed here. The accepted PPC64 iterator source from PR #130 is reused unchanged.

The exact project-only delta is recorded in `patches/dyld-132.13-libdsc-ppc64.patch`; machine-readable provenance is in `patches/dyld-132.13-libdsc-ppc64.json`.

## Historical note

`docs/provenance/dyld-132.13-ppc-static-library-arch.md` records the earlier conservative PPC32 pin used to make the static helper deterministic on PowerPC. That record remains valid history, but its dsc architecture selection is superseded by the PPC32+PPC64 contract documented here.

No compilation, archive creation, linking, shared-cache execution, installation, or hardware testing is performed on PowerPC-Darwin.org.
