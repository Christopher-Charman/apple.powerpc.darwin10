# IOAudioFamily-183.4.2: restore PPC64 target and byte-order semantics

Target: Apple's exact `IOAudioFamily-183.4.2` source in the 10.6.8 release inventory, upstream tag commit `fc14055f617b5cb305463906b4fa6af210d7793f`, pristine source tree `703741f7622df17bb30d594ce9035d28910ee9f5`.

This supersedes the earlier PPC32-only valid-architecture patch as the canonical pristine-to-working IOAudio delta. That earlier patch remains retained as historical provenance.

## Lineage

Apple's Leopard `IOAudioFamily-169.4.5` predecessor explicitly allowed PPC64 in the core IOAudioFamily KEXT and IOAudioFloatLib Development/Deployment configurations:

- IOAudioFamily: `VALID_ARCHS` included `ppc64`;
- IOAudioFloatLib: `VALID_ARCHS` included `ppc64`.

Snow Leopard replaced those target lists with `ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1` values containing `x86_64 i386 ppc`, dropping PPC64 while retaining extensive `__LP64__` source handling.

## Source adaptation

The Snow Leopard engine records audio stream byte order as little-endian for i386/x86_64 and big-endian only for `__ppc__`. Apple's GCC Darwin target defines `__ppc64__` separately for 64-bit PowerPC, so a restored PPC64 build would otherwise leave `kIOAudioEngineFlavorKey` unset.

The big-endian branch now covers both:

```
#elif __ppc__ || __ppc64__
```

Other reviewed architecture branches remain valid without mutation:

- PPC64 uses the generic `CFSwapInt32` fallback where the optimized `lwbrx` branch is PPC32-only;
- x86-only classic-mode sample flipping remains x86-only, as required for endian conversion;
- legacy user-client entry points use non-x86 paths for PowerPC;
- timer, timestamp, buffer and user-client paths already contain explicit `__LP64__` handling.

## Architecture restoration

The six IOAudioFamily/IOAudioFloatLib Development, Deployment and Default standard architecture sets now include `ppc64`, and their corresponding valid-architecture lists include PPC64. The existing PPC32 restoration is preserved within the same final state.

The pristine 10.6.8 snapshot remains untouched. Exact cumulative delta: `patches/IOAudioFamily-183.4.2-ppc-ppc64.patch`; machine-readable provenance: `patches/IOAudioFamily-183.4.2-ppc-ppc64.json`.

`tests/test_ioaudiofamily_ppc64.py` verifies the complete pristine-to-working project and source delta, the upstream pins, PPC64 architecture counts, byte-order classification, and retained LP64 paths.

No compilation, KEXT linking/loading, audio I/O, or hardware validation is performed on PowerPC-Darwin.org.
