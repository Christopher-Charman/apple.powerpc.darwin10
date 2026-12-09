# vim-44: restore PowerPC architecture selection in the Xcode build

Acceptance source base: canonical `PowerPC` commit
`8633de1a555ca83719bab05f50579dcf0f9e3bc4` after merged PR #397.
This review branch also carries the post-`uucp-11` documentation synchronization
prepared by PR #398.

Before this correction, the active and pristine Apple 10.6.8 `vim-44` trees
were byte-identical at
`fbd5eeb97f1b1d6cf5790755d5cab0474330ef55`.

## Demonstrated defect

The Snow Xcode project has one project-level Release setting:

`ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";`

Neither the `vim` nor `xxd` native target defines a target-level
`ARCHS`, so both inherit that project setting. In Snow Leopard/Xcode 3.2,
that standard 32/64 selector is the Intel architecture set and excludes
PowerPC.

## Correction

The working tree changes that one project-level setting to:

`ARCHS = ppc;`

This restores the PPC32 architecture for both Xcode-built command targets
without changing any other Vim source or generated configuration file.

Exact corrected state:

- pristine tree:
  `fbd5eeb97f1b1d6cf5790755d5cab0474330ef55`
- active tree:
  `79bb7a2029fb00df38b2e7ba3c1927447fc234f2`
- both contain 2,293 recursive entries including trees
- sole differing leaf:
  `vim.xcodeproj/project.pbxproj`
- pristine project blob:
  `98b0610879e36e811dd31cfa59c9d93214d537a1`
- active project blob:
  `802a2cf7418aae6f99abc57cb73b6e9ebc6d933e`

## Upstream PowerPC build evidence

The bundled Vim build system independently retains explicit PowerPC support:

- `src/configure.in` accepts `--with-mac-arch=ppc` and supplies
  `-arch ppc`;
- its `both` mode explicitly uses `-arch i386 -arch ppc`;
- `src/main.aap` chooses `ppc` when the host is not i386 and passes
  `--with-mac-arch=$arch`;
- `src/INSTALLmac.txt` documents
  `./configure --with-mac-arch=ppc`.

This provides direct source evidence that PPC is a supported architecture for
this Vim source line rather than an invented architecture value.

## Checked-in generated metadata boundary

The source snapshot contains generated GNU-build records from an Intel build:

- `src/auto/config.mk` records Intel `CFLAGS` / `LDFLAGS`;
- `src/auto/config.cache` records the same prior configure environment;
- `src/auto/pathdef.c` contains diagnostic strings describing prior build
  flags, including Intel and ARM slices.

Those files are **not** used as architecture authority for the selected Xcode
project setting. `config.mk` and `config.cache` are project file
references but are not in an Xcode Sources phase. `pathdef.c` is compiled,
but its architecture strings are diagnostic text only; they do not set
compiler or linker flags.

The checked-in `src/auto/config.h`, which is used through
`HAVE_CONFIG_H`, contains no `WORDS_BIGENDIAN`, pointer-size,
long-size or CPU-selector result that contradicts PPC32. It records
`SIZEOF_INT 4`, which is compatible with the accepted PPC32 target.

An alternate GNU make/configure build must be reconfigured for its selected
PowerPC architecture. This audit does not claim the stale generated Intel
configure records are reusable as a PowerPC GNU-build configuration.

## Release lineage

Mac OS X 10.5.8 uses `vim-39`; Snow 10.6–10.6.2 uses `vim-43`; Snow
10.6.3–10.6.8 uses `vim-44`. The Darwin 9A581 build manifest records an
earlier Vim product under global `RC_ARCHS = "ppc i386"`, providing
historical PowerPC product precedent without claiming source identity.

## Validation boundary

This is a source/build-setting correction and static audit only. It does not
claim successful compilation, linking, Mach-O architecture inspection,
terminal/editor behavior, plugin/language integration, alternate GNU-build
reconfiguration, image integration or G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
