# top-67: cumulative PowerPC source acceptance

Acceptance source base: canonical `PowerPC` commit
`84c6ef3dd11a2643ce98614d240b631e806d806b` after merged PR #391.
This review branch also carries the post-#391 documentation synchronization
prepared by PR #392; no additional `top-67` source mutation is introduced here.

The canonical working tree already contains the architecture correction merged
by PR #113. This acceptance does **not** reapply or broaden that patch. It pins
and independently reviews the complete current `top-67` component state.

## Exact cumulative state

- pristine 10.6.8 tree: `90da75875c3f9987fdf0247a9cf583830582ef35`
- active PowerPC tree: `c0b1bef4912183f6734d6372ff974a9623a67189`
- both trees contain 85 recursive entries
- the only differing leaf is `top.xcodeproj/project.pbxproj`
- pristine project blob: `d9607246caf342160cc412d3b9e098d0cd4a2988`
- active project blob: `aef4c27b9a1447057f9850e8446c34a21fd11a67`

The active project is exactly the pristine project with the two project-level
`ARCHS = "$(ARCHS_STANDARD_32_64_BIT)"` settings replaced by
`ARCHS = ppc`.

## Build-setting boundary

The two corrected settings are the Debug/Release configurations for the
**PBXProject**. This matters because the `libtop` native target has no
target-level `ARCHS` setting and therefore inherits the project PowerPC
architecture. The `top` executable target separately retains
`ARCHS = "$(NATIVE_ARCH)"` in its own Debug/Release configurations, which
overrides the project value for that target.

That retained behavior is consistent with building the final executable
natively on a PowerPC host; it is **not** evidence that an Intel-hosted
cross-build forces the executable itself to PowerPC. Cross-host build behavior
is outside this source-only acceptance boundary.

The aggregate `All` target includes both `libtop` and `top`, and the
`top` framework phase links the produced `libtop.a`.

## PowerPC implementation evidence

The final Snow source explicitly understands PowerPC process CPU types.
`pid.c` handles both `CPU_TYPE_POWERPC` and `CPU_TYPE_POWERPC64` and
uses `__ppc__` / `__ppc64__` to distinguish native from foreign
processes. No endian-specific implementation selector was found in the
component source.

Historical lineage is package-level rather than byte-identical:
Mac OS X 10.5.8 uses `top-39`, while every Snow Leopard 10.6.x manifest uses
`top-67`. The Darwin 9A581 build manifest also records an earlier `top`
version under global `RC_ARCHS = "ppc i386"`, confirming direct PowerPC
product precedent without claiming source identity.

## Acceptance

The existing #113 project-level architecture restoration is accepted as the
complete cumulative PowerPC working state for `top-67`. Historical patch and
provenance records remain intact and are linked to this independent acceptance.

This is static source/build-setting validation only. It does not claim
successful compilation, linking, executable/library architecture inspection,
cross-host Xcode behavior, process sampling correctness, UI behavior, image
integration or G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
