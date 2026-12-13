# configd_plugins-75: materialize the Snow Leopard configd plugin dependency

## Source identity

Apple's Darwin 10.6.8 superproject pins `configd_plugins` at commit:

```
d33301af1af04f57c3a4c2ce0d29c95cca256333
```

That Apple OSS commit is `configd_plugins-75` and has exact tree:

```
1fe3c89ae20b91a4267965d330ffd3ef88a6be14
```

with 26 tracked blobs. The active source at `src/powerpc/configd_plugins-75/` is materialized byte-for-byte and mode-for-mode from that exact tree, including the executable modes of the two Kicker helper scripts.

This project is a 10.6.8 superproject dependency rather than one of the 326 shipping release-manifest projects.

## Existing PowerPC intent

The source has explicit PowerPC behavior rather than merely being architecture-neutral:

- the Project Builder file contains a `configd_plugins_ppc` aggregate target whose product is labelled `PPC only`;
- that aggregate target depends on the `ATconfig` bundle;
- the general `all` aggregate includes both the normal plugin aggregate and the PowerPC-only aggregate;
- `InterfaceNamer.bproj/ifnamer.c` contains an explicit `#if defined(__ppc__)` path reserving Ethernet unit zero for the primary interface.

No PowerPC selector restoration is justified in this pinned source. The canonical action is exact materialization.

## Scope distinction

This is recovery of an Apple-pinned Snow Leopard base-system networking/configuration dependency. It is not a modern MacPorts compatibility layer or an image-specific adaptation.

## Validation boundary

This promotion proves source identity, provenance and retained PowerPC intent only. It does not claim that the plugins compile, link, load into configd, or behave correctly on hardware.

Compilation and integration testing remain deferred to owner-controlled PowerPC homelab systems after source/dependency closure. No compilation is performed on PowerPC-Darwin.org.
