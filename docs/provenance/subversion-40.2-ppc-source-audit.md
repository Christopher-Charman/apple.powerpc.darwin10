# subversion-40.2: reviewed unchanged PowerPC Snow source

Acceptance base: canonical `PowerPC` commit `a29a50206e131d2ab103302cd58e878e514a9285`, immediately after merged PR #369.

Apple's active and pristine 10.6.8 `subversion-40.2` trees are byte-identical at
`52301a403c7642652d97d0cae03a377b979763fe`. The packaged upstream source is Subversion 1.6.16, with Apple SHA-1 `c1a050bd8ad2444eb6729b8a7f451960711af2df`.

Snow's Subversion sequence is `subversion-33` (10.6–10.6.1), `subversion-35` (10.6.2–10.6.6), `subversion-40.1` (10.6.7) and `subversion-40.2` (10.6.8). The final source is therefore reviewed on its own Snow build/configuration path rather than being treated as byte-identical to Leopard's older `subversion-16`.

## Architecture/build review

The Apple wrapper `Makefile` (blob `4dfa3bce0a03673875045f2539eea21b6a974bc3`) uses `CoreOS/ReleaseControl/GNUSource.make` and does not impose an Intel-only `ARCHS` or `VALID_ARCHS` list. CoreOSMakefiles-63 supplies the normal XBS path in which `Common.make` derives compiler `-arch` options from `RC_ARCHS` and `Standard/Implicit.make` folds them into `CFLAGS`.

Apple's local packaging patches preserve that architecture flow:

- `files/configure.diff` explicitly adds `$RC_CFLAGS` to Darwin dynamic-library and bundle link commands.
- `files/Makefile.in.diff` adds `$(CFLAGS)` to the SWIG Python and Ruby wrapper compilation paths.
- the Perl multi-version loop explicitly invokes its generated Makefile with `ARCHFLAGS="$(RC_CFLAGS)"`.
- `spawn.diff` selects Apple's `apr_proc_spawn` API only under `__APPLE__`.
- `xcode.diff` adds the Xcode-specific SSH behavior under Darwin APIs; it does not select a CPU family.
- the Python framework and generated-output fixes are architecture-neutral.

No Apple packaging patch introduces `i386`, `x86_64`, `VALID_ARCHS` or a replacement architecture list.

## Upstream PowerPC recognition

The final Subversion Autoconf source explicitly contains a `powerpc-apple-darwin*` host case. Its bundled `config.guess` Darwin path falls back to `powerpc` for an unknown processor and emits the detected processor as an Apple Darwin host; bundled `config.sub` accepts both `powerpc` and `powerpc64` machine names.

The PowerPC-specific Berkeley DB compatibility branch is not selected by Apple's package because the wrapper configures Subversion with `--without-berkeley-db`.

## Acceptance

Mutation: **none**. The exact final Snow source is accepted unchanged as the PowerPC working source. This acceptance covers static source/build-configuration compatibility only; it does not claim successful compilation, Apache module loading, language-binding loading, repository access, network interoperability or runtime validation.

No compilation is performed on powerpc-darwin.org.
