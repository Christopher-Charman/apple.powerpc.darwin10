# libsecurity_manifest-36064: explicit PowerPC32 native targets

## Source identity

Apple's Snow Leopard `libsecurity_manifest-36064` tag resolves to commit `ad563acf10599546e25f9029f680c55d670927f9`. The immutable 10.6.8 release tree is `cc27d6c356eac0964d0a4e7a0c61e07e318c2941`; its Xcode project blob is `1d052c96b8ec8352bdb4e1cfe0b21660cfd9edbd`.

The immediately preceding Apple release is `libsecurity_manifest-29384`, commit `7d0ce97a8cb540f7d983e0a40ab2876a68e72fdc`. Its native targets also inherit architecture selection rather than setting an explicit architecture.

Before this correction, the active `src/powerpc/libsecurity_manifest-36064` tree was byte-identical to the immutable Snow release tree.

## Snow target-selection gap

The 36064 project has two native products:

- `security_manifest`, a framework target;
- `libsecurity_manifest`, a static-library target containing the implementation sources.

Each target has Development, Deployment and Default configurations. None of those six native target configurations sets `ARCHS` or `VALID_ARCHS`, and the three PBXProject configurations also leave architecture inherited.

That was sufficient when the predecessor was built in Apple's PPC-era environment, but it does not explicitly select a PowerPC slice in Snow's host/default architecture environment. For the PowerPC reconstruction, native target selection must therefore be made explicit rather than inherited from the build host.

## Correction

Development, Deployment and Default for both native targets now set:

- `ARCHS = ppc`;
- `VALID_ARCHS = ppc`.

The PBXProject configurations are intentionally unchanged. No source/header/resource blob, target dependency, install path, framework/static-library product name, optimization policy or version is changed.

The resulting active tree is `d637efe3b423114071becbec57a0738b5d00994b`.

Exact delta: `patches/libsecurity_manifest-36064-ppc32-targets.patch`.
Machine-readable record: `patches/libsecurity_manifest-36064-ppc32-targets.json`.
Regression: `tests/test_libsecurity_manifest_36064_ppc32_targets.py`.

## Verification boundary

The source regression pins the pristine release tree/project blob, verifies the exact project-only mutation, requires PPC32 selection in all six native target configurations, confirms the three project configurations remain architecture-neutral, and verifies all implementation/header blobs remain identical to the Snow release snapshot.

No compilation, linking, framework/static-library loading, manifest parsing, Security framework behavior or runtime validation is performed on PowerPC-Darwin.org.
