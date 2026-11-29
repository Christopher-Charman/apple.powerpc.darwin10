# Libc-594.9.5: gate Rosetta allocator compatibility on translated PPC only

Target: Apple's exact `Libc-594.9.5` from the 10.6.8 source baseline, upstream commit `7380dc7cf0fc04550c72f34d38088b4db8668f40`, release tree `c577656a4766b334a0c8e0d6bc8dbd68c2bb4ae0`.

## Evidence

Leopard `Libc-498.1.7` uses the older scalable allocator directly. Snow Leopard introduces `magazine_malloc.c` and, in `create_scalable_zone()`, replaces normal large-allocation behavior on every `__ppc__` and `__ppc64__` slice with `zeroify_scalable_zone()`. The adjacent Apple comment says this exists specifically for “PPC applications executing via Rosetta”.

The same 10.6.8 source baseline already provides the intended discriminator in XNU's `libkern/OSCrossEndian.h`: `_OSRosettaCheck()` queries `sysctl.proc_native`, and `IF_ROSETTA()` executes only inside the translation space. Libc's pthread implementation already consumes that helper for Rosetta-specific thread behavior. `magazine_malloc.c` also already performs a `sysctlbyname()` query during the same allocator initialization path, so the discriminator does not introduce a new class of early-init dependency.

## Adaptation

- include `<libkern/OSCrossEndian.h>` for PPC/PPC64 builds;
- retain Apple's zero-fill compatibility implementation unchanged;
- call it only inside `IF_ROSETTA()`;
- leave Intel, ARM, normal Snow magazine allocation, `posix_memalign`, and pristine release snapshots unchanged.

This removes a Rosetta-only compatibility cost from native PowerPC and PPC64 builds. It is a source-level correction and a strong candidate explanation for part of the community's Alpha 5 allocation regression, but it does **not** claim the ~20× Xbench difference is fully explained until the exact benchmark/image/library path is reproduced on hardware.

Exact delta: `patches/Libc-594.9.5-native-ppc-rosetta-zero-fill.patch`. No compilation or runtime benchmark is performed on PowerPC-Darwin.org.
