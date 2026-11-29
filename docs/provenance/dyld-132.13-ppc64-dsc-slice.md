# dyld-132.13: restore the PPC64 dsc static-library slice

Target: Apple's exact Snow Leopard 10.6.8 `dyld-132.13` source, upstream commit `aa1d7f7a6fb257f393648940bfc32c06fa886458`, release tree `24bbd98dada6742b194fbf0b9f236ce93e80ee69`.

This is an incremental target-wiring restoration from PowerPC commit `ef2443348c910b2bf6498a5bcb5da384da1d2bab`.

## Dependency closure

The Xcode project makes `update_dyld_shared_cache` depend explicitly on the `dsc` target, whose product is `libdsc.a`.

The preceding PPC64 work has already established:

- PPC64 shared-cache construction and the `Pointer64<BigEndian>` launch-cache architecture (#127);
- PPC64 cache recognition in `dyld_shared_cache_iterate_segments()` (#130);
- the PPC64 main dyld executable target (#129);
- the PPC64 `libdyldapis.a` slice consumed by Libsystem (#132).

The remaining dsc target itself was inconsistent with those source paths. Its Release configuration remained pinned to `ppc`, while Debug had no explicit PowerPC architecture selection.

## Restoration

Both dsc configurations now select:

```
ARCHS = "ppc ppc64";
```

No dsc implementation source is changed here. The PPC64 parser dispatch is already canonical in #130 and remains independently guarded.

The older `dyld-132.13-ppc-static-library-arch` patch remains historical provenance for the initial conservative PPC32 pin. Its dsc architecture is superseded by this PPC32+PPC64 target contract.

Exact incremental delta: `patches/dyld-132.13-ppc64-dsc-slice.patch`. Machine-readable provenance: `patches/dyld-132.13-ppc64-dsc-slice.json`.

No compilation, archive creation, linking, shared-cache execution, installation, or hardware validation is performed on PowerPC-Darwin.org.
