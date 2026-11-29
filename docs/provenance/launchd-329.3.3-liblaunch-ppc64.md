# launchd-329.3.3: restore the PPC64 liblaunch static slice

Target: Apple's exact Snow Leopard 10.6.8 `launchd-329.3.3` source, upstream commit `c7e42775ac53457c214e0d44e0978ac95f8f5a79`, pristine source tree `de2e1307a0fea7673db994b2b417caad86d2fe33`.

PowerPC base: `0cda24ee0ed5876ccf26ed3faf75b4b0fa0dc247`.

Reference lineage: Leopard `launchd-258.25`, commit `613b191503acf5c7feb576ac25d3952091a60d40`.

## Dependency requirement

`Libsystem-125.2.11/Makefile` includes `-llaunch` in its mandatory library set and links a separate dylib for each architecture in `RC_ARCHS`. A PPC64 Libsystem slice therefore requires a matching PPC64 `liblaunch.a` input.

Snow's liblaunch target already declares PPC64 valid:

```
VALID_ARCHS = "armv5 armv6 armv7 i386 ppc ppc64 ppc7400 ppc970 x86_64";
```

but its only target configuration still selects:

```
ARCHS = "$(NATIVE_ARCH_ACTUAL)";
```

That makes the archive depend on the build host instead of the PowerPC development target.

Leopard's liblaunch configuration retained the same native-arch mechanism but explicitly defined its pre-Xcode-3.1 universal 32/64 set as `ppc i386 ppc64 x86_64`, confirming PPC64 lineage for this static library.

## Source-width review

The Snow liblaunch sources already contain the needed 64-bit behavior:

- `liblaunch.c` has an explicit `__LP64__` control-message alignment path and serializes variable data on 64-bit word boundaries.
- launch data uses `size_t`, `long long`, fixed-width integer fields, and pointer-sized object references rather than a PPC32-only wire format.
- `libvproc.c` maps shared memory through `vm_address_t`.
- Snow XNU's PowerPC machine VM header defines `vm_offset_t` as `uintptr_t` under `__ppc64__`; `vm_address_t` is an alias of `vm_offset_t`.
- the MIG contract uses fixed-width `uint64_t`/Mach types for 64-bit values and pointer data.

No liblaunch source file in this target introduces an x86-only implementation path that must be replaced for PPC64.

## Restoration

The liblaunch Release target now selects only the owned PowerPC architectures:

```
ARCHS = (
    ppc,
    ppc64,
);
```

No launchd implementation source is changed. The pristine 10.6.8 snapshot remains unchanged.

Exact delta: `patches/launchd-329.3.3-liblaunch-ppc64.patch`. Machine-readable provenance: `patches/launchd-329.3.3-liblaunch-ppc64.json`.

No compilation, archive creation, Libsystem linking, installation, service execution, or hardware validation is performed on PowerPC-Darwin.org.
