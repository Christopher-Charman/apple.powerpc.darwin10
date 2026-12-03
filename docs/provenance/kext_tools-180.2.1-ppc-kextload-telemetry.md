# kext_tools-180.2.1: scope kextload's K32 telemetry to Intel

## Source lineage

- Target: Apple's 10.6.8 release member `kext_tools-180.2.1`, annotated tag `e14d621a5e3fb38adaaddc1218a7c13a92f56c8b`, commit `02f62e8e0ee729ceca91f359a2d818a49938cb63` at [apple-oss-distributions/kext_tools](https://github.com/apple-oss-distributions/kext_tools/tree/kext_tools-180.2.1). License: APSL 2.0, retained in `APPLE_LICENSE`.
- Immutable comparison: `src/releases/10.6.8/kext_tools-180.2.1/`. The working `kextload_main.h` matched it before this change.
- Predecessor: Apple's `kext_tools-177` from the 10.6 release, annotated tag `8832e2bb7c3fd407ba360a9e85572c412455c926`, commit `2b0117d77f04379018cce5b424c2f93ddd5b7d30`. Its `kextload_main.h` had no K32 telemetry flag. This comparison identifies when the behavior appeared; no predecessor source is copied into the working tree.

## Source correction

Apple's 180.2.1 `kextload_main.h` defines `LOG_32BIT_KEXT_LOAD_INFO_8980953` for every nonembedded architecture. Its guarded code in `kextload_main.c` classifies a KEXT as K32-only when its architecture list lacks `x86_64`, then writes to `com.apple.kextload.32bitkext.path`. A PPC or PPC64 KEXT naturally lacks `x86_64`, so desktop PPC `kextload` reports it as an Intel K32-only KEXT. The source comment explicitly describes K64-only systems and an `x86_64` probe.

The active header now defines that flag only for nonembedded `__i386__` and `__x86_64__` builds. The Intel path and KEXT load behavior are unchanged. The exact incremental edit is `patches/kext_tools-180.2.1-ppc-kextload-telemetry.patch`; the official release snapshot remains untouched. The prior OF Boot cache integration tree `45439a6bc35af1b23f44101b39fd1e21f2008c86` is preserved in its historical manifest; the new active component tree is `2474b66f7a0592b0eb0f46ae62d370f3712d4b26`, differing from that prior tree only in `kextload_main.h`.

## Source-only verification and limits

`python3 -m unittest discover -s tests -p 'test_kext_tools_ppc_kextload_telemetry.py' -v` checks the exact patch against the immutable release, confirms the predecessor lacked the flag, and evaluates the guard for desktop PPC/PPC64, Intel and embedded configurations. It also checks that the existing `x86_64` probe and telemetry sites stay guarded by the flag. The corresponding CI workflow runs only this Python source test. No compilation, linking, binary inspection, image integration or hardware runtime test was performed or authorized.
