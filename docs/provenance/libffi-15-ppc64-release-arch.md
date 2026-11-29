# libffi-15: restore the PPC64 Release slice

## Target and regression

Target: Apple's exact Snow Leopard `libffi-15` source, upstream commit `11f305b05348a944dd6b6b49f776886ddc797496`, pristine 10.6.8 tree `b0e5c056f7ba9131a8580f30936d557e00409ad5`. Before this change the tracked PowerPC working tree exactly matched the immutable 10.6.8 snapshot.

Apple's Leopard `libffi-10` predecessor, commit `61a33a3d7f1c89c93d19d761b8d854bcbea23232`, has this project-level Release architecture list:

- `ppc`
- `ppc64`
- `i386`
- `x86_64`

Snow Leopard `libffi-15` retains `ppc`, `i386`, and `x86_64` but removes only `ppc64` from that Release list.

The source implementation did not remove PPC64 support. The same `libffi-15` target still compiles `ppc64-darwin_closure.S`; `ppc-ffi_darwin.c` and `ppc-darwin.S` contain dedicated `__ppc64__` ABI paths; the public architecture headers accept `__ppc__ || __ppc64__`. The native target's Release configuration does not override `ARCHS`, so it inherits the project Release architecture list.

The omission therefore suppresses a still-implemented PowerPC64 dylib slice rather than reflecting removal of the ABI implementation.

## Correction

Add `ppc64` back beside `ppc` in the project Release `ARCHS` list. Preserve all existing Intel slices, target settings, source files, exported-symbol settings, and the pristine release snapshot.

Exact delta: `patches/libffi-15-ppc64-release-arch.patch`; manifest: `patches/libffi-15-ppc64-release-arch.json`.

`tests/test_libffi_ppc64_release_arch.py` verifies the exact 10.6.8 release-to-working delta and patch bytes, the inherited Release architecture contract, and the retained PPC64 implementation/source-phase evidence.

This is source-only slice restoration. No libffi build, dylib link, ABI call test, or executable validation is performed on PowerPC-Darwin.org.
