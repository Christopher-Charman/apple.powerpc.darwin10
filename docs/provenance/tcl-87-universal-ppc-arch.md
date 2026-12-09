# tcl-87: restore PowerPC slices in ReleaseUniversal configurations

The tracked `tcl-87` working tree was byte-identical to Apple's 10.6.8 snapshot before this change: tree `8f3ae7a14805d0e2d0013aa87b443183fc49b719`, upstream commit `ebda5d20e96b1e1693bf5fd7fa12b2d6ff473c9f`.

Five Tcl project configurations are explicitly named `ReleaseUniversal` variants. Each has a contradictory pair of settings:

- `ARCHS = "$(ARCHS_STANDARD_32_64_BIT)"`, which selects the Snow Leopard Intel 32/64 set;
- `CFLAGS = "-arch i386 -arch x86_64 -arch ppc -arch ppc64 ..."`, which explicitly requests all four Intel and PowerPC slices.

The project also retains dedicated historical `ReleasePPC10.3.9SDK` and `ReleasePPC10.2.8SDK` configurations with `ARCHS = ppc`, so PowerPC support is part of the retained build model rather than an inferred new port.

Correction: replace the five Intel-standard `ARCHS` selectors with the explicit architecture set already declared by their CFLAGS: `i386 x86_64 ppc ppc64`. This preserves the intended universal semantics instead of converting these configurations into PPC-only builds.

Affected configurations are ReleaseUniversal, ReleaseUniversal gcc42, ReleaseUniversal llvmgcc42, ReleaseUniversal10.4uSDK, and ReleaseUniversal10.5SDK. The pristine release snapshot is unchanged.

No Tcl compilation or runtime testing is performed on PowerPC-Darwin.org.

## Independent cumulative acceptance — 9 December 2026

The exact #119 correction has now been independently rebound to the complete current component state by [`tcl-87-ppc-source-audit.md`](tcl-87-ppc-source-audit.md). The active tree is `757fe445778d557bca0e81817c80215cb928bc77`; the pristine 10.6.8 tree remains `8f3ae7a14805d0e2d0013aa87b443183fc49b719`. Their only path delta is the Tcl Xcode project described above, and the cumulative audit pins both project blobs and the exact five-setting transformation. No additional Tcl source mutation is introduced by that acceptance.
