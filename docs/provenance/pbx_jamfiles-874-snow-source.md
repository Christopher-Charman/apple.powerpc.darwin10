# pbx_jamfiles-874: materialize the Snow Leopard Project Builder Jam dependency

## Source identity

Apple's Darwin 10.6.8 superproject pins `pbx_jamfiles` at commit:

```
a516ea779bb9aa780158afa03d5b1624a6f6a5ce
```

That Apple OSS commit is `pbx_jamfiles-874` and has exact tree:

```
f56fc0342e6814410ad596343c958905aa9db30a
```

with 14 tracked blobs.

The active working source at `src/powerpc/pbx_jamfiles-874/` is materialized byte-for-byte and mode-for-mode from that exact tree. No source file is modified during promotion.

Like `project_makefiles`, this is not one of the 326 first-party 10.6.8 release-manifest members. It is an explicit build-system dependency pinned by Apple's Darwin 10.6.8 source superproject.

## Existing PowerPC build contract

The upstream Jam rules already retain PowerPC as a first-class build architecture:

- `compatibility.jam` defaults `ARCHITECTURES` from `RC_ARCHS`;
- `SUPPORTED_ARCHITECTURES` and `VALID_ARCHS` both include `ppc` and `ppc64`;
- `files.jam` intersects supported, included and valid architectures and emits `-arch` for each selected architecture;
- `commands.jam` and `process.jam` carry per-architecture compile/link state;
- kernel compilation paths in `process.jam` contain explicit PowerPC handling.

There is no architecture removal to reverse in this pinned source. The canonical action is reviewed-unchanged materialization.

## Dependency-closure role

The official 326-project release manifest describes shipping source membership but does not contain every build input. Apple's 10.6.8 superproject pins `pbx_jamfiles` separately, alongside other build/dependency projects. Materializing it preserves the official Snow Leopard build-system lineage instead of substituting modern MacPorts or later community build machinery.

## Validation boundary

This promotion establishes source identity, provenance and PowerPC-capable Jam build semantics only. It does not claim successful Project Builder/Jam execution, compilation, linking or installation.

Those build/runtime stages remain reserved for the owner-controlled PowerPC homelab systems after source and dependency closure. No compilation is performed on PowerPC-Darwin.org.
