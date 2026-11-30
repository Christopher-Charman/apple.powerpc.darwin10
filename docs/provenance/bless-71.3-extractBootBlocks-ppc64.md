# bless-71.3: restore the PPC64 extractBootBlocks slice

Target: Apple's exact `bless-71.3` source in the 10.6.8 release inventory, upstream tag commit `c0bab34069d4e230651eaaaa8b6a08a598edcdd5`, pristine source tree `f0a0645258d6aeda53d1ac976810646ea47b5d4b`.

Before this edit the tracked PowerPC working tree was byte-identical to the pristine 10.6.8 snapshot.

## Apple lineage

Apple's Leopard predecessor `bless-63.2` explicitly declares:

```
VALID_ARCHS = "ppc ppc64 i386";
```

for the `extractBootBlocks` Embedded, Release and Debug target configurations.

Snow Leopard `bless-71.3` preserves the same three target-level `VALID_ARCHS` declarations, including PPC64, but its project Release/Debug architecture arrays are only `i386, x86_64, ppc`. With no target-local `ARCHS` override, the project selection suppresses a target architecture that the target itself still declares valid.

The `extractBootBlocks` target consists of a single `extractBootBlocks.c` source unit. That file is semantically unchanged between `bless-63.2` and `bless-71.3` and uses width-aware `Size` / `size_t` values for its resource and write sizes. It has no architecture-specific PPC/x86 implementation branch and no target dependency on the broader `bless` executable.

## Restoration

The three `extractBootBlocks` configurations receive an explicit target-local architecture list:

```
ARCHS = (
    ppc,
    ppc64,
    i386,
);
```

This restores the exact architecture family already represented by each configuration's `VALID_ARCHS`. It does not add x86_64 to the target and does not change `bless`, `libbless`, `minibless`, `setOFLabel`, `firmwaresyncd`, or any project-wide architecture setting.

Exact delta: `patches/bless-71.3-extractBootBlocks-ppc64.patch`; machine-readable provenance: `patches/bless-71.3-extractBootBlocks-ppc64.json`.

`tests/test_bless_extractbootblocks_ppc64.py` verifies the exact pristine-to-working delta, the three-config scope, source identity and the untouched project architecture policy.

No compilation, boot-block extraction, filesystem mutation, boot testing, or hardware validation is performed on PowerPC-Darwin.org.
