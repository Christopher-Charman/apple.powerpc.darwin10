# zsh-53: reviewed unchanged PowerPC source

Acceptance source base: canonical `PowerPC` commit `b58d96fee901f162178c1de36ec08f2e3d978c71` after the zlib-23.4 public-status synchronization.

The active and pristine Apple 10.6.8 `zsh-53` trees are byte-identical at `b8e07e488ab78708a41886e2ac896474955b2c5f`. This is also the exact tree of Apple's public `zsh-53` tag: annotated tag `fce73dcfdc637f7c7c2d85205e5caf3aebc9cda0`, commit `b9009abf0561eaaad12e2ae4d32fe3e17b722fe6`. The package has 1,319 recursive entries, including 1,250 blobs.

## Release lineage

Every Leopard 10.5.1–10.5.8 manifest selects `zsh-48`; every Snow Leopard 10.6–10.6.8 manifest selects `zsh-53`. Both Apple wrappers build through `CoreOS/ReleaseControl/GNUSource.make`, retaining the XBS architecture route used by shipped PowerPC Leopard.

## Published source and Apple patch boundary

Apple pins upstream zsh 4.3.9 as `zsh-4.3.9.tar.bz2` (Git blob `7a647275f908c310948e2076cbf910e536f49ce2`, 2,659,602 bytes). `zsh.plist` declares SHA-1 `7c80e1ad6b311ee5877172a1a7e0161a9a60da70`. The wrapper extracts this archive and applies eight checked-in Apple patches with zero fuzz; its post-configure `config.h.ed` only disables RLIMIT_RSS and poll facilities.

The patch set covers Darwin utmp naming, strip behavior, argv[0] validation, documentation selection, Subversion completion syntax, Darwin preprocessor behavior, a path-length guard, and a signal diagnostic. None selects Intel over PowerPC or introduces a CPU-width/endian constant.

## Architecture and Darwin configuration review

The wrapper does not replace XBS architecture selection with an Intel-only list, and its strip stage does not remove a PowerPC slice. The bundled GNU configuration machinery remains explicitly PowerPC-capable: `config.guess` handles Darwin via `uname -p` with historical `unknown` fallback to `powerpc`; `config.sub` accepts `powerpc`, `powerpc64`, and Darwin tuples; and the Darwin loadable-module path in `configure` uses the selected compiler with Darwin bundle flags rather than an Intel-specific linker path.

Apple's `configure-traditional-cpp.patch` removes an OS-wide Darwin `-traditional-cpp` rule and is architecture-neutral. The remaining patches are likewise CPU-neutral.

## Acceptance

Mutation: **none**. Apple's exact `zsh-53` source is accepted unchanged for the PowerPC working tree.

This is static source/build-policy reconciliation only. It does not claim successful compilation, shell or module loading, interactive/completion behavior, image integration, or G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
