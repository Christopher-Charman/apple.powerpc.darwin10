# zip-11.1: reviewed unchanged PowerPC source

Acceptance source base: canonical `PowerPC` commit
`7f956f953013c630f88f042c9c7f5e6a4206f382` after merged PR #410.

The active and pristine Apple 10.6.8 `zip-11.1` trees are byte-identical
at `4e728861d6b1a36ecefc34448a536cfaa59ad6b9`.

That tree is also the exact tree of Apple's public `zip-11.1` tag:
annotated tag `fdbbdc8e8d31d53102abaa651e856f215d1757c0`,
commit `18276af6ea95b30195c29dcaae86afada9ce78ba`. The package contains
11 recursive blobs.

## Release lineage

Apple's Leopard 10.5.1–10.5.8 manifests select `zip-9`; every Snow Leopard
manifest from 10.6 through 10.6.8 selects `zip-11.1`.

The official Leopard `zip-9` tree therefore provides a shipped-PowerPC
predecessor for the wrapper/build policy rather than relying only on generic
upstream portability.

## Build and architecture policy

Both the Leopard and Snow Apple wrappers include
`CoreOS/Standard/Standard.make` and pass XBS `RC_CFLAGS` through the
actual zip and unzip compile/link commands.

For `zip-11.1`:

- `zip/Makefile` passes `$(RC_CFLAGS)` in both `LOCAL_ZIP` and
  `BIND="$(CC) $(RC_CFLAGS)"`;
- `unzip/Makefile` passes `$(RC_CFLAGS)` in both `LOC` and
  `LD="$(CC) $(RC_CFLAGS)"`;
- neither wrapper replaces XBS architecture selection with an Intel-only
  architecture list.

The corresponding Leopard `zip-9` wrappers use the same RC_CFLAGS
propagation pattern for both zip and unzip, providing direct continuity of
the PowerPC build route.

## Apple patches and published source archives

The component deliberately stores the upstream programs as pinned published
archives and applies Apple's local changes during the build:

- `zip/zip30.zip`, Git blob
  `e7e3ad8e68dfe052fb3d052c2e2bd2b513910a1c`, SHA-1
  `4f244128ee8fa3fc07eedfee3d4ac634dcabd492` as declared by `zip.plist`;
- `unzip/unzip552.tar.gz`, Git blob
  `ef39c84a52fd0263a028953707818cb1037b0edb`, SHA-1
  `1831bd59b9e607a69052f83b263384895e2d4a19` as declared by `zip.plist`.

The regression opens both exact archives without executing them. It confirms
the Zip payload contains the `unix/Makefile` selected by Apple's `generic`
build and the UnZip payload contains the `unix/Makefile` selected by Apple's
`macosx` build. Those **selected target blocks** contain no hard-coded `-arch i386` or
`-arch x86_64` selector; Apple supplies architecture flags through
`RC_CFLAGS` from the outer wrappers. The full upstream UnZip makefile does
contain architecture-specific rules for unrelated legacy targets (for example
NeXT `nextfat`); those are not selected by Apple's `macosx` build and are not
part of the accepted Darwin build path.

The checked-in component `README` is stale metadata: it still says
`Zip 2.32`, while `zip/Makefile`, `zip.plist`, and the actual bundled
`zip30.zip` all identify Zip 3.0. The audit records that discrepancy rather
than treating the README text as source-version authority.

The source audit therefore locks and inspects the exact Apple archives and
reviews the Apple wrapper/patch boundary rather than pretending those archive
blobs are already exploded working files.

The checked-in Apple patches are CPU-neutral:

- `zip/patch-Apple` adds Darwin fseeko use, safer posix_spawn execution and
  unsigned/size handling;
- `unzip/patch-unix_unix.c` changes permission application ordering;
- `unzip/patch-quarantine` applies the Darwin quarantine API to extracted
  files;
- `unzip/patch-CVE-2008-0888` fixes inflate-table pointer/free handling.

None selects Intel over PowerPC or introduces a host-endian constant.

## Acceptance

Mutation: **none**. Apple's exact `zip-11.1` package is accepted unchanged
for the PowerPC source tree, with its archive-plus-patch packaging model kept
explicit in provenance.

This is static source/build-policy reconciliation only. It does not claim
successful compilation, archive creation/extraction, quarantine behavior,
CVE-path execution, image integration or G4/G5 runtime validation.

No compilation is performed on PowerPC-Darwin.org.
