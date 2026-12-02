# AppleOnboardAudio-258.3.1: AOAHALPlugin PowerPC SDK-bound target

## Incremental identity

This reconciliation starts from PowerPC commit `4984e8c1ae5871ffc125638e92c91b5f0113d98c`, active audio tree `a3b1bafb8c40897b55d000857b85aa0c88c8d8f5`.

The resulting active tree is `d206c601e7c8726350d4914de8d0507115400470`. The immutable Leopard donor remains upstream commit `46f2f8a643cc36e1332feece6e39dd42a37302ab`, donor tree `88fd23eb2748bfbdd0899d62fc01358f627c56a7`.

All implementation source remains donor-identical. The incremental project delta adds `VALID_ARCHS = ppc` to the four AOAHALPlugin configurations.

## Accepted target

`AOAHALPlugin` is a one-source user-space Mach-O bundle. Its source phase contains only `HALPlugin/AOAHALPlugin.c`, its PBX target has zero target dependencies, and its Debug, Debug_KPrintf, Release and Default configurations now explicitly select PPC.

The source has no architecture-specific preprocessor branches or PPC/x86 code paths; the architecture decision is a build slice constraint rather than a source fork.

## Represented OSS dependencies

The bundle links CoreFoundation, CoreAudio and IOKit frameworks. Exact Snow OSS sources in this repository represent the CoreFoundation and IOKit user interfaces used by the source:

- `src/powerpc/CF-550.43/CoreFoundation.h`;
- `src/powerpc/IOKitUser-514.16.50/IOKitLib.h`.

## Snow SDK boundary

The donor header includes `CoreAudio/AudioDriverPlugIn.h`. That CoreAudio framework header is not represented in the public OSS source graph. Under the repository source policy this is retained as an explicit Snow SDK/framework dependency rather than reconstructed or fabricated.

This target is therefore accepted as a **Snow SDK-bound PowerPC source/build target**, not as a fully source-closed runtime component.

## Acceptance boundary

The source/build-policy restoration does not validate the closed CoreAudio framework ABI, plug-in loading, HAL callbacks, audio-device enumeration, CoreAudio property semantics or audio I/O.

No compilation, linking, plug-in loading, CoreAudio execution, device enumeration, audio I/O or hardware validation is performed on PowerPC-Darwin.org.

Incremental delta: `patches/AppleOnboardAudio-258.3.1-aoa-hal-plugin-ppc.patch`.
Manifest: `patches/AppleOnboardAudio-258.3.1-aoa-hal-plugin-ppc.json`.

## Subsequent target-level project updates

The aggregate AppleOnboardAudio working-tree hash advances as later targets in the same Xcode project are reconciled. AOAHALPlugin therefore retains `d206c601e7c8726350d4914de8d0507115400470` as its historical acceptance tree in the manifest while the regression continues to require donor-identical implementation blobs and the accepted HAL target settings in the current active tree.
