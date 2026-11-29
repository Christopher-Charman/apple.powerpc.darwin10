# dyld-132.13: restore the PPC64 shared-cache builder

Target: Apple's exact Snow Leopard 10.6.8 `dyld-132.13` source, upstream commit `aa1d7f7a6fb257f393648940bfc32c06fa886458`, release tree `24bbd98dada6742b194fbf0b9f236ce93e80ee69`.

Donor: Apple's Leopard `dyld-97.1`, commit `038de1519d13a9bd83d8580aa41d84031a754a04`.

## Why this is a restoration

Snow's dyld runtime still contains an explicit `__ppc64__` shared-region path and XNU retains the PPC64 shared-region ABI. However Snow removed the corresponding PPC64 implementation from `update_dyld_shared_cache`: the architecture type disappeared, fat and thin PPC64 slices were explicitly ignored, rebaser/binder specializations were removed, the cache-region specializations and dispatch disappeared, `-arch ppc64` was removed, and the cache-tool target excluded `ppc64`.

Leopard's last PowerPC-capable dyld source contains the complete missing implementation. This change adapts that Apple implementation to Snow's newer `ArchPair`, file-layout, cache-suffix and `calculateRelocBase()` APIs instead of copying unrelated Leopard code.

## Restored source surface

- `Architectures.hpp`: `ppc64` uses `Pointer64<BigEndian>`.
- `MachOLayout.hpp`: fat and thin PPC64 slices instantiate `MachOLayout<ppc64>`; PPC64 reports `CPU_TYPE_POWERPC64`.
- `MachORebaser.hpp`: PPC64 reports the correct CPU type and restores the donor relocation-base rule: use the first writable segment when it lies more than 4 GiB from the image base, otherwise use the image base.
- `MachOBinder.hpp`: PPC64 uses 8-byte generic vanilla pointer relocations.
- `update_dyld_shared_cache.cpp`: restores PPC64 graph naming, cache regions, cache suffix, writable-segment 64 KiB alignment, architecture dispatch, `-arch ppc64`, and native PPC host discovery of the PPC64 cache when `hw.optional.64bitops` is available.
- `dyld.xcodeproj`: restores PPC64 as a valid architecture for the shared-cache tool target only.

The cache layout uses Apple's donor values: read-only `0x7FFF80000000`, writable `0x7FFF70000000`, read-only size `0x7FE00000`, writable size `0x20000000`.

## Thin PPC endian correction

The Snow source correctly identifies a thin PPC Mach-O with big-endian `magic` and `cputype`, but then passed `cputype` and `cpusubtype` to `compatibleSubtype()` through `OSSwapLittleToHostInt32()`. That makes the subtype filter inconsistent with the already-established big-endian PPC file format. The PPC branch now uses `OSSwapBigToHostInt32()`; the restored PPC64 branch uses the same big-endian conversion.

## Scope boundary

This PR restores **shared-cache generation**, not the main PPC64 dyld executable target. Snow removed the Leopard `dyld64.exp` export-list arrangement and changed the main target's export configuration. That target is therefore reconciled independently rather than being silently widened in this patch.

No compilation, linking, installation or cache generation is performed on PowerPC-Darwin.org. The repository CI validates source identity, donor-adaptation invariants and project wiring only.
