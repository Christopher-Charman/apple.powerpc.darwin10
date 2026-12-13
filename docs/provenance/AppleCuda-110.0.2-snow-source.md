# AppleCuda-110.0.2: Snow Leopard PowerPC historical ADB controller

## Source identity and classification

`AppleCuda-110.0.2` is Apple's last published AppleCuda source, tag `AppleCuda-110.0.2`, commit `9ffadd585758abb84d7b2a2c9d722a991d93d29c`, dated October 20, 2005, exact upstream tree `33f69b500dece2e7421b669795249076f27b426a`.

It is materialized at `src/powerpc/AppleCuda-110.0.2/` as a separately published historical PowerPC platform dependency. It is not relabelled as a 10.5.8 or 10.6.8 release member.

Nine of the ten active blobs are byte-identical to Apple's tag. The only mutation is `AppleCuda.pbproj/project.pbxproj`, which adds `VALID_ARCHS = ppc` to the AppleCuda KEXT target. The resulting active tree is `8ddd28d2474a1ac432fe35d31b4e6f4e253d1cb2`.

## ADB controller closure

The AppleCuda source phase contains exactly:

- `AppleCuda.cpp`;
- `AppleCudaUserClient.cpp`;
- `IOCudaADBController.cpp`.

`IOCudaADBController` subclasses `IOADBController` from the active IOADB core. `AppleCuda::start()` allocates, initializes, attaches, and starts that controller directly, so the CUDA ADB path does not require the unavailable ApplePMU service.

The KEXT personality matches `IOProviderClass = AppleVIADevice` and `IONameMatch = cuda`. The active `AppleVIA-151.0.1` source provides that provider class.

## Snow API continuity

Snow XNU retains the IOKit services AppleCuda consumes: workloops, interrupt/timer event sources, device-memory mapping, service publication/notification, power-management registration, RootDomain PM settings, IOUserClient lifecycle/property/notification interfaces, and the legacy PM message/setting keys.

The source's RootDomain `registerPMSettingController` call matches Snow's callback ABI. Its `gPMAutoWakeSymbol`, `gPMAutoPowerSymbol`, and `gPMRestartPowerLossSymbol` are local symbols constructed from Snow's public PM setting keys.

The embedded dependency on `com.apple.kernel.6.0` is also represented in Snow XNU through `System.kext/PlugIns/System6.0.kext`.

AppleCuda's `Cuda_PE_*` functions are local wrappers that install the historical platform-expert hooks for time-of-day, poll input, restart/halt and IÂ²C operations; they are not missing external symbols.

## ApplePMU boundary

The compiled AppleCuda/IOCuda sources do not service-match `ApplePMU` and do not call the PMU-specific `registerForPMUInterrupts`, `sendMiscCommand`, or `deRegisterClient` interfaces. AppleCuda therefore closes the open CUDA-era ADB path independently of the remaining PMU boundary. Historical ApplePMU donor source is now pinned separately, but no Snow-compatible ApplePMU provider is accepted by this record.

## Acceptance boundary

This is source/API/build-policy acceptance for a separately published historical PPC controller dependency. It does not claim release membership, compilation, linkage, KEXT loading, VIA register safety, interrupt delivery, ADB transactions, RTC/IÂ²C operation, sleep/wake correctness or hardware validation.

No compilation, KEXT loading, VIA MMIO, ADB traffic, RTC/IÂ²C transactions, or hardware validation is performed on PowerPC-Darwin.org.

Exact metadata delta: `patches/AppleCuda-110.0.2-ppc-arch.patch`.
Manifest: `patches/AppleCuda-110.0.2-ppc-arch.json`.
Regression: `tests/test_apple_cuda_snow_source.py`.
