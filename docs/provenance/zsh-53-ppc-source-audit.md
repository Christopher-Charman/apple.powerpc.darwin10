# zsh-53: restore an ABI-consistent PPC32 configure architecture policy

Acceptance source base: canonical `PowerPC` after the zlib-23.4 source
frontier. This record supersedes the initial unchanged-source proposal on this
branch after deeper review of Apple's actual GNU/XBS configure path.

## Exact source state

- pristine Apple 10.6.8 / public `zsh-53` tree:
  `b8e07e488ab78708a41886e2ac896474955b2c5f`
- active PowerPC tree:
  `68674dd9924d87afb0429eff5babf6fa07d5f23e`
- both trees contain 1,319 recursive entries / 1,250 blobs
- sole differing leaf: `Makefile`
- pristine Makefile blob:
  `c8eae8a193b5f4853e23dec65adedcf23da076ef`
- active Makefile blob:
  `dcbbea5d6bf14caa2c1ab8890bb361440fc6c194`

The source/archive payload and all eight Apple source patches remain unchanged.

## Demonstrated Snow build-policy defect

The accepted `CoreOSMakefiles-63` path does **not** configure GNU sources
separately per architecture:

- `Common.make` sets `BuildDirectory = $(OBJROOT)`;
- `CC_Archs = $(RC_ARCHS:%=-arch %)`;
- `Implicit.make` folds `CC_Archs` into `CFLAGS`;
- `GNUSource.make` has one `ConfigStamp` and runs one
  `cd $(BuildDirectory) ... $(Configure)` invocation.

That matters for zsh. Its configure logic executes ABI-width probes and writes
the results into the one shared generated `config.h`, including:

- `LONG_IS_64_BIT` from `sizeof(long)`;
- `OFF_T_IS_64_BIT` from `sizeof(off_t)`;
- `INO_T_IS_64_BIT` from `sizeof(ino_t)`;
- `RLIM_T_IS_LONG_LONG` from the relative width of `rlim_t` and `long`.

These are not advisory values. `Src/zsh.h` uses `LONG_IS_64_BIT` to choose
the `zlong` / padding model, and `Src/glob.c` branches on the long/off_t
width results.

Snow 10A432 globally supplies `RC_ARCHS = "i386 x86_64"`; its zsh-53 block
has no project override. One universal configure executable can therefore
record one width result for two different ABIs and reuse it for both slices.

## PowerPC correction and historical boundary

Leopard 9A581 globally supplies `RC_ARCHS = "ppc i386"`; its shipped zsh-48
block likewise has no project override. Both slices are 32-bit, so the
configure-generated width results are consistent across the historical
universal product.

The Snow zsh-53 wrapper now sets, before including `GNUSource.make`:

`override RC_ARCHS := ppc i386`

The `override` form is intentional: this project-specific ABI constraint must
not be defeated by an inherited or command-line Snow architecture set. It
retains a same-width Intel build-host slice while restoring PPC32, matching the
known Leopard product boundary.

This correction does **not** claim a PPC64 zsh product. A future PPC64 zsh
would require a separate per-architecture configure/build design so 32-bit and
64-bit generated configuration are not shared.

No endian configure result is frozen by this choice: the reviewed zsh
configure sources contain no `AC_C_BIGENDIAN` / `WORDS_BIGENDIAN` policy.

## Preserved source identity

The exact zsh 4.3.9 archive remains pinned by `zsh.plist` SHA-1
`7c80e1ad6b311ee5877172a1a7e0161a9a60da70`. Apple's patch set remains
CPU-neutral; Darwin `config.guess` and `config.sub` retain PowerPC /
PowerPC64 recognition. Those facts are useful source-portability evidence, but
they are not sufficient by themselves to make Snow's pristine mixed-width
wrapper safe.

Exact source patch:
`patches/zsh-53-ppc32-configure-arch.patch`.

This is source/build-policy validation only. No compilation, configure
execution, shell/module execution, image integration, or G4/G5 runtime
validation is performed on PowerPC-Darwin.org.
