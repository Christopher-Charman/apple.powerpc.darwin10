# keymgr-22: restore PPC/PPC64 target architectures

Target: Apple's exact `keymgr-22` source in the 10.6.8 release inventory, upstream tag commit `2be8b49dc839680794891e5f6e4ca0723d46793a`, pristine source tree `ca43ae7e238ed29faaa3204c0c54a7cac6e514f1`.

The tracked PowerPC working tree was identical to the pristine 10.6.8 source before this change.

## Lineage

Apple's Leopard predecessor `keymgr-18` explicitly declared:

```
VALID_ARCHS = "ppc ppc64 i386";
```

Snow Leopard's `keymgr-22` Xcode target removed that declaration and carries no replacement `ARCHS` or `VALID_ARCHS` setting. In the Snow Leopard/Xcode 3.2 build environment that leaves the target dependent on the default architecture set rather than preserving the predecessor's PowerPC eligibility.

The source itself still explicitly supports both PowerPC widths:

- architecture selection includes `defined(__ppc__) || defined(__ppc64__)`;
- LP64 list insertion uses `OSAtomicCompareAndSwap64Barrier`;
- LP64 per-thread initialization uses `OSAtomicCompareAndSwap64`;
- PowerPC unwind/image registration paths remain present.

## Restoration

The target Default configuration now declares:

```
ARCHS = "ppc ppc64";
```

No keymgr implementation code is changed. The pristine 10.6.8 snapshot remains untouched.

Exact delta: `patches/keymgr-22-ppc64-target.patch`. Machine-readable provenance: `patches/keymgr-22-ppc64-target.json`.

`tests/test_keymgr_ppc64_target.py` verifies the exact pristine-to-working project delta, source pins, restored architecture list, and retained PPC64/LP64 source paths.

No compilation, linking, installation, or runtime validation is performed on PowerPC-Darwin.org.
