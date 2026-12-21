# AppleRAID-4.0.6 PPC architecture pin

Official Apple 10.6.8 source: `src/releases/10.6.8/AppleRAID-4.0.6/`. The PowerPC working project already differs from the immutable Apple snapshot: nine `VALID_ARCHS` settings explicitly include PPC. Preserve those existing edits.

Twelve build configurations still used `ARCHS = "$(NATIVE_ARCH_ACTUAL)"`, selecting the host architecture rather than the intended PowerPC build target. Replace those twelve selectors with `ARCHS = ppc`, without changing the existing PPC-inclusive `VALID_ARCHS` settings. The exact incremental patch is `patches/AppleRAID-4.0.6-ppc-arch.patch`.

This is PPC32 source-target selection only. The later review in `AppleRAID-4.0.6-source-dependency-boundary.md` closes the KEXT source dependency on `IOStorageFamily-116.1.41`/xnu, closes the user-library CF/IOKitUser/IOStorage source side, and explicitly bounds `MediaKit.framework` to the `artest` diagnostic target as a closed Snow SDK/runtime interface. `tools/native-appleraid-4.0.6-ppc-build.sh` prepares the next aggregate thin-PPC build gate. Native compile/link, KEXT load, diagnostic execution, RAID/LVM mutation, storage runtime and hardware behavior remain unverified.
