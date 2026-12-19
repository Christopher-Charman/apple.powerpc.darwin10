# AppleMacRISC2PE-187.0.5: accept PFParse as the host-side platform-function parser

## Source identity

The immutable Apple donor remains:

- tag: `AppleMacRISC2PE-187.0.5`;
- upstream commit: `a47009027ed6522bf20bf0c367519bfd0450d251`;
- donor tree: `3f27ade4fda1d317cd8e38fd9ac78594a6d89cb8`;
- tracked entries: 30.

The current active working tree remains
`28284ca57517a9e8e3b1a117ea9c9a21311911ab`. This acceptance introduces no
new mutation to `src/powerpc/AppleMacRISC2PE-187.0.5`: the existing
donor-to-working delta remains limited to
`AppleMacRISC2PE.xcodeproj/project.pbxproj` from the previously accepted
runtime KEXT/monitor build-policy work. `PFParse.c`,
`IOPlatformFunction.cpp`, and `IOPlatformFunction.h` remain byte-identical
to Apple's donor.

## PFParse target

`PFParse` is PBX tool target `B00EEA8D0416BED705CE0DA1`. It is not a KEXT
and has no PBX target dependencies. Its source phase compiles exactly:

- `IOPlatformFunction/PFParse.c`;
- `IOPlatformFunction/IOPlatformFunction.cpp`.

Development, Deployment, and Default use `-DPFPARSE` and set
`PRODUCT_NAME = PFParse`. The project intentionally does not pin `ARCHS` or
`VALID_ARCHS` for this host utility. That host-native policy is retained:
the utility should be built for the machine performing the source/build work,
rather than silently coupling the project definition to the architecture of
the KEXT products it inspects.

## Source/API closure

`PFParse.c` supplies a normal command-line `main()`, a built-in `-s`
standard-test path, and stdin parsing for serialized `platform-do-*`
properties.

The shared IOPlatformFunction source deliberately supports that user-space
parser build:

- `IOPlatformFunction.h` switches from IOKit/libkern C++ class headers to
  stdio plus `libkern/OSTypes.h` under `PFPARSE`;
- `IOPlatformFunction.cpp` excludes the kernel `IOPlatformFunction` object
  implementation and metaclass declarations under `PFPARSE`;
- the parser routines `getNextCommand`, `scanSubCommand`, and
  `scanCommand` remain available as free functions to PFParse.

This is therefore a source/API acceptance of Apple's existing host utility,
not an architecture-metadata inference and not a new implementation.

## Native qualification boundary

`tools/native-applemacrisc2pe-pfparse-ppc-build.sh` is the later Darwin 10
PowerPC gate. It leaves the Xcode project host-native, but explicitly requests
`ARCHS=ppc`, `VALID_ARCHS=ppc`, the Snow 10.6 SDK and deployment target for
the qualification build, then requires a thin PPC executable and records
binary metadata. It does not load a KEXT or perform hardware actions.

Accepted here:

- exact Apple PFParse implementation source;
- exact shared parser implementation/header source;
- the existing host-native PBX tool contract;
- the explicit `PFPARSE` source/API split;
- a reproducible native PPC compile/link inspection gate.

Not claimed:

- native compilation or linking has run;
- PFParse standard tests have run on Darwin 10 PowerPC;
- any KEXT is built, loaded, or exercised;
- ApplePMU, platform-function runtime, or hardware behavior is validated.

No compilation or hardware action is performed on PowerPC-Darwin.org.
