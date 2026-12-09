# tcl-87: cumulative PowerPC source acceptance

The canonical `PowerPC` tree already contains the Tcl architecture restoration merged by PR #119. This acceptance does **not** reapply or widen that patch; it independently pins and validates the cumulative `tcl-87` state against the pristine 10.6.8 source.

Acceptance base: `d238b1ed001ed70111ab784f1720a065da2d8535` (merged PR #376).

## Exact cumulative state

- pristine 10.6.8 tree: `8f3ae7a14805d0e2d0013aa87b443183fc49b719`
- active PowerPC tree: `757fe445778d557bca0e81817c80215cb928bc77`
- pristine Tcl project blob: `f9ce5a56b6560062dc51116ea003dfe5b39ed54b`
- active Tcl project blob: `e20042943dce8edd9159242d235c4f58d8674e14`
- the only pristine-to-active path delta is `tcl/tcl/macosx/Tcl.xcodeproj/project.pbxproj`

The project delta is exactly the five restorations introduced by PR #119: each affected `ReleaseUniversal` configuration replaces Snow Leopard's Intel-only `ARCHS_STANDARD_32_64_BIT` selector with `i386 x86_64 ppc ppc64`. Each of those same configurations already declares the identical four architecture slices in `CFLAGS`.

The affected configurations are:

- `ReleaseUniversal`
- `ReleaseUniversal gcc42`
- `ReleaseUniversal llvmgcc42`
- `ReleaseUniversal10.4uSDK`
- `ReleaseUniversal10.5SDK`

Dedicated historical `ReleasePPC10.3.9SDK` and `ReleasePPC10.2.8SDK` configurations remain explicitly `ARCHS = ppc`, providing direct retained PowerPC build-model evidence. No other Tcl, Tk, extension, test, Makefile or plist payload differs from the pristine Snow tree.

## Acceptance

The existing #119 source correction is accepted as the cumulative PowerPC working state for `tcl-87`. The historical patch and provenance remain intact; their reviewer state is updated to point at this independent cumulative audit.

This is static source/build-configuration validation only. It does not claim successful Tcl compilation, linking, test-suite execution, framework loading, interpreter behavior or G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
