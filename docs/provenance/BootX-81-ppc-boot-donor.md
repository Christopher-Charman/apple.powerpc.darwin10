# BootX-81: recover the last Leopard PowerPC bootloader source

## Source identity

- Apple OSS project: `BootX`
- tag: `BootX-81`
- upstream commit: `814114e6a6cf10dfa512c520f5a1c1fb9c58a432`
- upstream tree: `bbdabe9d297a565705316039581861f438791389`
- repository snapshot: `src/releases/10.5.8/BootX-81/`
- tracked blobs: 99
- imported subtree identity: exactly `bbdabe9d297a565705316039581861f438791389`

The source is an official Mac OS X 10.5.8 release member. Apple did not publish BootX in the 10.6.x OSS manifests, so it is retained as a Leopard PowerPC donor source rather than silently classified as a Snow Leopard release member.

## Boot-chain relevance

BootX is not a generic historical candidate. Its own build/install contract is PowerPC-specific:

```
INCLUDED_ARCHS=ppc
```

and its install rules place:

```
bootx.bootinfo
bootx.xcoff
```

under `/usr/standalone/ppc`.

The source also contains PowerPC-specific boot/runtime helpers such as `OSBacktrace_ppc`. This makes `BootX-81` a concrete Open Firmware boot-chain donor for Snow Leopard-on-PowerPC source restoration even though the 10.6.8 OSS release manifest no longer publishes it.

## Scope

This admission recovers the exact Apple source only. It does not assert that Leopard BootX can be copied unchanged into a Snow Leopard image. Snow Leopard kernel/cache, device-tree, booter environment and platform-driver interfaces must be reconciled before any promoted working copy is accepted.

No BootX source is modified in this change. No compilation, image installation, boot-device mutation or hardware boot validation is performed on PowerPC-Darwin.org.

## Reviewed Snow Leopard working-source promotion

The immutable donor above remains unchanged. A separate active working copy is
now materialized at `src/powerpc/BootX-81/`, tree
`02d999f120006e11e4174b8d07aa166d5249f95d`.

The active copy is not a blind reversion: it updates the PPC boot-argument
structure to Snow revision 2, initializes Snow's added `exdata` fields, and
adds Snow's MKext2 startup-cache location ahead of the original Leopard
`Extensions.mkext`/loose-extension fallbacks. The corresponding active Snow
`kext_tools-180.2.1` cache policy now publishes `OFBooter=BootX` and a PPC
MKext2 slice.

The donor snapshot remains classified as Leopard source. See
`docs/provenance/BootX-81-snow-source.md` for the reviewed working-source
delta and acceptance boundary.
