# IOADBFamily-6: Snow Leopard PowerPC core ADB source

## Source identity

The immutable 10.5.8 donor remains `src/releases/10.5.8/IOADBFamily-6/`, Apple tag `IOADBFamily-6`, commit `228caa6338975842d71d2bb671c967214c02d83b`, exact tree `2a1a5e26636168143bdff3a3def412f004ffea1c`.

The active Snow Leopard PowerPC core is materialized at `src/powerpc/IOADBFamily-6/`, acceptance tree `42f6b32802beffb62eed375cf25eb519415df19a`.

Every C/C++/header blob remains donor-identical. The only changed blob is `IOADBFamily.pbproj/project.pbxproj`.

## Core/PMU split

The donor KEXT compiles four provider-neutral ADB core sources plus `platform/drvApplePMU/IOPMUADBController.cpp`. Its only hardware personality is `IOPMUADBController`, matched to `AppleMacIODevice` named `adb`.

The Leopard/Snow public release-source graph contains ApplePMU consumers but no source-complete `ApplePMU` service implementation. Historical Apple xnu-1.1 implementation source and later OpenPMU interface-reconstruction evidence are now pinned separately; neither is an accepted Snow provider. Promoting the donor KEXT unchanged would therefore publish and compile a PMU controller whose Snow-compatible provider contract is still unresolved.

The active core project therefore:

- compiles only `IOADBBus.cpp`, `IOADBController.cpp`, `IOADBControllerUserClient.cpp`, and `IOADBDevice.cpp`;
- removes `IOPMUADBController.cpp` from the KEXT source phase;
- removes `IOPMUADBController.h` from the KEXT public headers phase;
- removes the `IOPMUADBController` IOKit personality from the embedded Info.plist;
- explicitly sets `VALID_ARCHS = ppc` on the IOADBFamily KEXT target.

The PMU `.cpp` and `.h` files remain byte-identical in the active source tree for provenance and future dependency work; they are simply not compiled, exported, or advertised as an accepted Snow target.

## Runtime role

With the PMU-dependent subclass excluded, IOADBFamily is a provider-neutral family/core KEXT. Concrete open hardware controllers can link against `IOADBController` and provide their own matching/lifecycle implementation.

The separately published AppleCuda source supplies exactly such a controller (`IOCudaADBController : public IOADBController`) for CUDA-era PowerMac systems. IOADB core therefore does not need a synthetic hardware personality to be useful.

## Acceptance boundary

This is source/API/build-policy acceptance for the ADB core only. It does not accept `IOPMUADBController`, claim an ApplePMU provider implementation, establish PMU-based ADB on PowerBooks, or validate compilation, linkage, KEXT loading, ADB traffic, input events, power transitions, or hardware behavior.

No compilation, KEXT loading, input-device mutation, ADB bus traffic, or hardware validation is performed on PowerPC-Darwin.org.

Exact project delta: `patches/IOADBFamily-6-core-ppc.patch`.
Manifest: `patches/IOADBFamily-6-core-ppc.json`.
Regression: `tests/test_ioadb_core_snow_source.py`.


## Follow-on state — 19 December 2026

This record intentionally preserves the earlier core-only acceptance at tree
`42f6b32802beffb62eed375cf25eb519415df19a`. It is no longer the current
active IOADBFamily state.

After the later ApplePMU client contract was source-closed, the donor-identical
`IOPMUADBController` source/header and Apple personality were separately
re-admitted. The current active IOADBFamily tree is
`894750c7a79597a68534e56a230e12b2e96a9443`; its only donor delta is still
`VALID_ARCHS = ppc`. See
`docs/provenance/IOADBFamily-6-pmu-adb-snow-source.md`. The ApplePMU provider
itself remains non-active pending its native PowerPC gate and explicit
promotion.
