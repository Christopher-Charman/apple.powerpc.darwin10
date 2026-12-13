# Libcurses-24: materialize the Snow Leopard curses compatibility dependency

## Source identity

Apple's Darwin 10.6.8 superproject pins `Libcurses` at commit:

```
fc65992abf54a403bd2cd5aa1a0b24531b214f02
```

That Apple OSS commit is `Libcurses-24` and has exact tree:

```
113107c2b4288ae0c08544e1e735796c59df9732
```

with 52 tracked blobs. The active working source at `src/powerpc/Libcurses-24/` is materialized byte-for-byte and mode-for-mode from that exact tree. No source file is modified during promotion.

`Libcurses` is not one of the 326 first-party 10.6.8 release-manifest projects. It is an explicit source dependency pinned by Apple's 10.6.8 superproject.

## PowerPC review

The pinned C/header source contains no explicit Intel, PowerPC, endian or LP64 preprocessor selector. Its Project Builder makefile delegates architecture selection to Apple's `pb_makefiles` layer:

- `PROJECT_TYPE = Library`;
- `MAKEFILEDIR = $(MAKEFILEPATH)/pb_makefiles`;
- `MAKEFILE = library.make`;
- `pb_makefiles-1001` is already present in the canonical Snow source tree and independently source-audited for PowerPC.

No architecture-specific source correction is therefore introduced into `Libcurses-24` at this stage.

## Scope distinction

This is recovery of Apple-pinned Snow Leopard base-system source. It is not a modern MacPorts curses replacement, compatibility overlay, or A5/Beta image modification.

## Validation boundary

This promotion establishes exact source identity, dependency provenance and source-level architecture review only. It does not claim successful compilation, linkage, installation, terminal behavior or runtime compatibility.

Compilation and integration testing remain deferred to owner-controlled PowerPC homelab systems after the canonical source/dependency graph is closed. No compilation is performed on PowerPC-Darwin.org.
