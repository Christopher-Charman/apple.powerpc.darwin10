# dyld-132.13: close the PPC64 dsc helper path

Target: Apple's exact Snow Leopard 10.6.8 `dyld-132.13` source, upstream commit `aa1d7f7a6fb257f393648940bfc32c06fa886458`, release tree `24bbd98dada6742b194fbf0b9f236ce93e80ee69`.

This is an incremental restoration from PowerPC commit `6430c188ac9caf2180bba90196d859319d1dea23`, after the PPC64 shared-cache backend and main dyld executable target were restored.

## Link and API closure

The Xcode project makes `update_dyld_shared_cache` depend explicitly on the `dsc` target, whose product is `libdsc.a`. The earlier shared-cache restoration widened the tool target and restored the PPC64 cache backend, but `dsc` still had a PPC32-only Release architecture and no explicit PowerPC Debug architecture.

The helper's public `dyld_shared_cache_iterate_segments()` function also recognized only i386, x86_64 and PPC32 cache magic. A cache generated as `dyld_v1   ppc64` therefore fell through to `-1` even though the working launch-cache source now contains the required `ppc64` architecture abstraction.

## Restoration

Both dsc Debug and Release configurations now select:

```
ARCHS = "ppc ppc64";
```

The iterator now maps:

```
dyld_v1   ppc64
```

to `dyld::walkImages<ppc64>()`.

That type is not synthesized here. It is the `Pointer64<BigEndian>` architecture restored in the preceding PPC64 shared-cache work, alongside PPC64 Mach-O layout, rebasing, binding and cache-region support.

The original `docs/provenance/dyld-132.13-ppc-static-library-arch.md` remains the historical record of the first conservative PPC32 pin; its dsc architecture is superseded by this PPC32+PPC64 closure.

Exact incremental delta: `patches/dyld-132.13-ppc64-dsc.patch`. Machine-readable provenance: `patches/dyld-132.13-ppc64-dsc.json`.

No compilation, archive creation, linking, shared-cache execution, installation, or hardware testing is performed on PowerPC-Darwin.org.
