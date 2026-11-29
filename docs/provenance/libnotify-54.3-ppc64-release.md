# Libnotify-54.3: restore the PPC64 static-library slice

Target: Apple's exact Snow Leopard 10.6.8 `Libnotify-54.3` source, upstream commit `3fc56736039177aa14343aba66c936355816f0d5`, pristine tree `7e626c25a337eeebdddd3a2f6640354f304b5cb6`.

PowerPC base: `a260f7e6633f45ab45c22cac6ed3377ce47085b0`.

Historical donor: Leopard `Libnotify-36`, commit `48bfaba53ac6c9953e9bf26a49b6c8a29745b9b2`.

## Previous conservative restoration

The first PowerPC source pass replaced Snow's Intel-only `ARCHS_STANDARD_32_64_BIT` project selector with `ARCHS = ppc`. That made the static library PPC32-buildable without asserting PPC64 compatibility.

The original patch, `patches/Libnotify-54.3-ppc-release.patch`, remains historical provenance. This review completes the deferred 64-bit dependency check and supersedes that PPC32-only final target.

## Dependency requirement

`Libsystem-125.2.11/Makefile` includes `-lnotify` in its mandatory library set and links each architecture in `RC_ARCHS` independently. A PPC64 Libsystem therefore needs a PPC64 `libnotify.a` slice.

The libnotify native target inherits its architecture from the project Release configuration, so the previous PPC32-only project setting constrained the actual archive.

## Source review

Snow's notify implementation is architecture-neutral at the ABI boundaries relevant to PPC64:

- public notification state is explicitly `uint64_t`;
- tokens, shared-memory slots and UIDs/GIDs use fixed-width or Darwin system types;
- Mach IPC uses `mach_port_t`, Mach message structures and MIG-generated fixed-width types;
- the notify MIG definition carries state as `uint64_t`;
- shared-memory token values are written with `htonl()` and read with `ntohl()`, preserving correct byte order on big-endian PowerPC;
- allocations are expressed in `sizeof(type)` and array counts rather than hard-coded pointer widths;
- dispatch-based delivery uses the libdispatch dependency whose PPC64 Release slice is already restored.

Snow originally selected a standard 32/64 project architecture, demonstrating that the source was already maintained as a 64-bit library on x86_64. Leopard's Libnotify build used the architecture-driven ReleaseControl/BSDCommon path rather than a PPC32-only source implementation.

## Restoration

The project Release architecture is now:

```
ARCHS = (
    ppc,
    ppc64,
);
```

No notify implementation source is changed. The pristine 10.6.8 snapshot remains unchanged.

Canonical pristine-to-working delta: `patches/Libnotify-54.3-ppc-ppc64-release.patch`. Machine-readable provenance: `patches/Libnotify-54.3-ppc64-release.json`.

No compilation, archive creation, Libsystem linking, notification-service execution, installation, or hardware validation is performed on PowerPC-Darwin.org.
