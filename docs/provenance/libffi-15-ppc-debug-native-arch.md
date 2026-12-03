# libffi-15: honour the native PowerPC Debug architecture

## Source and scope

Target: the PowerPC working copy of Apple's exact 10.6.8 `libffi-15` (tag commit `11f305b05348a944dd6b6b49f776886ddc797496`, MIT-style `LICENSE`). The pristine release tree `b0e5c056f7ba9131a8580f30936d557e00409ad5` remains untouched. Apple's PPC-compatible `libffi-10` predecessor is commit `61a33a3d7f1c89c93d19d761b8d854bcbea23232`. The source and project comparison used the official `apple-oss-distributions/libffi` tags `libffi-10` and `libffi-15`. The working tree already includes the separately recorded PPC64 Release architecture restoration.

## Problem and correction

The project-level Debug configuration sets `ARCHS = "$(NATIVE_ARCH_ACTUAL)"`, and the `libffi` target Debug configuration does not override `ARCHS`. Yet the same project Debug configuration puts `-arch ppc64` in `OTHER_CFLAGS`. On a native PPC32 host this asks Xcode for a PPC32 slice while forcing the C compiler's architecture option to PPC64. The PPC32 ABI path in `powerpc/ppc-ffi_darwin.c` and the PPC32 closure assembly remain present. A native PPC64 Debug selection already obtains its architecture from `ARCHS`; the extra C flag is unnecessary there too. This inherited flag is present in Apple's `libffi-10` and `libffi-15`, so the correction addresses a long-standing project-setting contradiction rather than reverting a Snow Leopard source regression.

Remove only the `-arch`, `ppc64` entries from Debug `OTHER_CFLAGS`; retain `-DMACOSX`, the native `ARCHS` setting, target configuration, and the existing four-slice Release list. Exact working-tree delta: `patches/libffi-15-ppc-debug-native-arch.patch`; machine-readable record: `patches/libffi-15-ppc-debug-native-arch.json`.

`tests/test_libffi_ppc64_release_arch.py` checks the pinned pristine project blob, both sequential exact patches, project/target Debug and Release settings, and retained PPC implementation source. This is source-only verification. No compilation, linking, build tools, binary inspection, or PPC runtime validation was performed.
