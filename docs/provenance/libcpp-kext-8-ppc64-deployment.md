# Libcpp_kext-8: restore PPC64 Deployment slice

Target: Apple's exact `Libcpp_kext-8` source in the 10.6.8 release inventory, upstream tag commit `03e204fc796ae1324ef992942a6339c110e48e11`, pristine source tree `f2a3d7d3b443cfe055c40d4ba0f765c59ef8e046`.

This change is independent of the already-landed zero-size array allocation correction in `new_opvnt.cc`. The Xcode project file itself still matched the pristine 10.6.8 snapshot before this edit.

## 64-bit source contract

The Snow Leopard Deployment configuration already builds:

```
ppc
i386
x86_64
```

The operator source files deliberately compile their compatibility bodies only for `i386` or `ppc`. Apple comments that the array new/delete implementations are "Defined in the kernel for 10.6 and later for all architectures". The already-present x86_64 archive therefore relies on kernel exports instead of duplicate operator bodies.

XNU 1504.15.3 exports the same allocation/runtime symbols needed by a PPC64 KEXT slice, including `__Znwm`, `__Znam`, `__ZdlPv`, `__ZdaPv` and `_kern_os_malloc`, with the implementations in `libkern/c++/OSRuntime.cpp`.

## Restoration

The Deployment architecture list now also contains `ppc64`. No operator source is widened or duplicated; PPC64 follows the existing x86_64 64-bit model and consumes the kernel-provided C++ runtime symbols.

The pristine 10.6.8 snapshot remains untouched. Exact delta: `patches/Libcpp_kext-8-ppc64-deployment.patch`; machine-readable provenance: `patches/Libcpp_kext-8-ppc64-deployment.json`.

`tests/test_libcpp_kext_ppc64_deployment.py` verifies the exact project-file delta and the kernel export/source evidence supporting the added slice.

No compilation, linking, KEXT loading, or hardware validation is performed on PowerPC-Darwin.org.
