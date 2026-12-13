# TwistedWords / TwistedXish superproject links: Twisted-9 successor closure

## Scope

The archived Darwin 10.6.8 superproject retains standalone `TwistedWords-3` and `TwistedXish-3` pins. Their packaged payloads are `TwistedWords-0.4.0.tar.gz` and `TwistedXish-0.1.0.tar.gz`.

The official Snow Leopard 10.6.8 release manifest instead selects `Twisted-9`, whose pinned payload is the monolithic `Twisted-8.2.0.tar.bz2`.

## Successor evidence

The exact active/release `Twisted-9` archive is Git blob `9cea7ea211bf7095f0dd8f67e07a2c7886b3ec10`, SHA-256 `e0602bb05e31f6100b6f9ab35cfa93ab9f7a1c50a351a0ddfcd236a923bddfb0`.

Direct archive inspection shows 81 entries under `Twisted-8.2.0/twisted/words/` and 8 entries under `Twisted-8.2.0/twisted/words/xish/`. The standalone Words and Xish generations are therefore consolidated into the monolithic Twisted source selected by Apple's Snow release manifest.

## Resolution rule

`TwistedWords` and `TwistedXish` are classified as **covered by the Twisted-9 monolithic release successor**. The historical superproject gitlinks remain lineage evidence; they are not separate active 10.6.8 components. Materialize an old standalone generation only if a future Snow consumer proves an old-only interface is required.

This is official base-system source closure, not Python package modernization, A5/Beta image work, or MacPorts compatibility work.

## Validation boundary

No new source component or binary target is introduced. Regression inspects the checked-in Twisted archive directly. No compilation, installation or runtime behavior is claimed.
