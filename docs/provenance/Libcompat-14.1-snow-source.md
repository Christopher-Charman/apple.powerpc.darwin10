# Libcompat-14.1: materialize the Snow Leopard compatibility-library dependency

## Source identity

Apple's Darwin 10.6.8 superproject pins `Libcompat` at commit:

```
edf2a13c125608950e3cdf6ab2ea5d03cdb8b981
```

That Apple OSS commit is `Libcompat-14.1` and has exact tree:

```
51219711ca96ada022b6290d49dfb9d6241dc271
```

with 28 tracked blobs in three Project Builder subprojects.

The active working source at `src/powerpc/Libcompat-14.1/` is materialized byte-for-byte and mode-for-mode from that exact tree. No source file is modified during promotion.

`Libcompat` is not one of the 326 first-party 10.6.8 shipping-manifest members. It is an explicit dependency pinned by Apple's 10.6.8 source superproject.

## PowerPC review

The pinned source contains no Intel-, PowerPC-, byte-order- or word-size-specific preprocessor branches. Its C implementation is architecture-neutral compatibility code.

The project delegates architecture selection to Apple's Project Builder make framework:

- the top-level project is a static Library;
- subprojects use `$(MAKEFILEPATH)/pb_makefiles`;
- the library uses `library.make` and subprojects use `subproj.make`;
- the canonical Snow Leopard `pb_makefiles-1001` source is already an accepted release source component with PowerPC source coverage.

There is therefore no source-level PowerPC selector to restore in `Libcompat-14.1` itself.

## Scope distinction

This is recovery of an Apple-pinned Snow Leopard base-system dependency. It is not a modern MacPorts compatibility patch, replacement libc layer, or image-specific adaptation.

## Validation boundary

This promotion establishes exact source identity and dependency provenance. It does not claim successful compilation, linking, installation or runtime behavior.

Compilation and integration testing remain deferred to owner-controlled PowerPC homelab systems after the canonical source/dependency graph is closed. No compilation is performed on PowerPC-Darwin.org.
