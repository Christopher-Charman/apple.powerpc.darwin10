# project_makefiles-126: materialize the Snow Leopard build-system dependency

## Source identity

Apple's Darwin 10.6.8 superproject pins `project_makefiles` at commit:

```
bf8c5b10bcc935d0afc39cf20f5624ae5779c580
```

That Apple OSS commit is tagged `project_makefiles-126` and has exact tree:

```
f0471e012c1d479b5f648a1bee4a503678503889
```

with 33 tracked blobs.

The active working source at `src/powerpc/project_makefiles-126/` is materialized byte-for-byte and mode-for-mode from that exact tree. No source file is modified during promotion.

This project is not one of the 326 first-party Mac OS X 10.6.8 release-manifest members. It is instead an explicit build-system dependency pinned by Apple's 10.6.8 source superproject, so its provenance class remains **Snow Leopard superproject dependency**, not shipping release member.

## PowerPC compatibility boundary

The make framework is architecture-generic and preserves the target architecture supplied by the release build:

- `common.make` derives the build architecture list from `RC_ARCHS`, then `TARGET_ARCHS`, then the host architecture only as the final fallback.
- per-architecture builds pass `RC_CFLAGS = -arch $$arch ...` and `TARGET_ARCH = $$arch`;
- application, tool, library and bundle rules collect architecture-specific products and use `lipo -arch` for multi-architecture output;
- project-level `INCLUDED_ARCHS` / `EXCLUDED_ARCHS` filtering is generic and contains no PowerPC exclusion.

There is therefore no justified PowerPC patch to apply to this source. The correct canonical action is reviewed-unchanged materialization of Apple's exact 10.6.8 superproject pin.

## Dependency-closure role

The official 326-project release manifest is a shipping-source inventory, not a complete rebuild graph. Apple's own 10.6.8 superproject pins 27 additional projects. `project_makefiles` is one of those extra build-system inputs and is required by older Project Builder style source trees retained in the Darwin 10 graph.

This promotion begins explicit closure of those superproject-only dependencies without replacing official sources with a community image, MacPorts compatibility layer or later toolchain.

## Validation boundary

This establishes source identity, provenance and PowerPC-compatible build-policy semantics only. It does not claim a successful PowerPC compile, link or installation.

Compilation and hardware validation remain deferred to the dedicated PowerPC build/test systems on the homelab when the source graph reaches that stage. No compilation is performed on PowerPC-Darwin.org.
