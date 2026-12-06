# libsecurity_codesigning-55005: PPC32 source-bearing target selection

Apple `libsecurity_codesigning-55005` is commit `7bb0401883500cceeb49be126de60aab7242cd82`; predecessor `libsecurity_codesigning-36885` is `afc7c637e940c939320155bf75b5ad40bebaf14a`. Pristine Snow tree: `64c0de7cb7e940199b1529ab1b3a98aa250cdf06`; project blob: `951bd003eb157d9712f4dd01882a4493819fe3d6`.

This project requires selective target boundaries. Four PBXNativeTargets exist, but only three compile source:
- `libsecurity_codesigning`: 41 source build-file entries
- `libintegrity`: 1 source build-file entry
- `libcodehost`: 1 source build-file entry

Those three source-bearing binary targets receive `ARCHS = ppc` and `VALID_ARCHS = ppc` in Development, Deployment and Default, for nine configurations total.

The `security_codesigning` framework target is deliberately excluded: it has headers and copy/export phases but no PBXSourcesBuildPhase. The DTrace, Requirements Language and Everything aggregate targets are also excluded, as are PBXProject configurations. No blanket project-level architecture setting is introduced.

The `36885 → 55005` upstream source delta is architecture-neutral: `lib/machorep.cpp` changes two display strings from `Architecture::name()` to `Architecture::displayName()`; the only project changes update `CURRENT_PROJECT_VERSION` from 36885 to 55005. No active source blob is modified by this PPC selection.

Resulting active tree: `59712e91bae002337dd7ce3e82269590e8573f1e`, based on `PowerPC` `d0648ad861ae5be27a5b9c0e0ff7561db2ee1f5a`.

No compilation, linking, codesigning operation, framework/static-library loading or runtime validation is performed.
