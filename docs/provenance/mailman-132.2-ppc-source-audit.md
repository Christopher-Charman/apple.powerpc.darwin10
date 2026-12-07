# mailman-132.2: reviewed unchanged PowerPC source

## Source identity

Apple's annotated `mailman-132.2` tag object is
`3fd9672a0ea84f18b6a415ee1c994d6fa4ae0b67` and resolves to commit
`247fe4eeae082f09dd6ad9121f84563dc2b66d54`.

The pristine and active Snow trees are identical:

```
src/releases/10.6.8/mailman-132.2  8ae12f07d44f91bbabf5258a3eddab0c49d07da9
src/powerpc/mailman-132.2           8ae12f07d44f91bbabf5258a3eddab0c49d07da9
```

Pinned blobs:

- `Makefile`: `351442025af2510d3d5e597b243635f1812722d1`
- `Mailman.Bin/mailman-2.1.14.tgz`: `56e262c2ccaa6e73c1e3086a3f095fb85522172c`
- `Mailman.Patch/apple-mods.diff`: `a81de018492a1c7386770814c600c81d25ab2a25`
- `Mailman.Patch/mailman-python-26-deprecation-md5-sha.diff`:
  `359f5369daa5c75fddaeda437344d71af00b30c1`

The textual Apple wrapper/patch blobs match the public Apple tag exactly.

## Snow release progression

- 10.6–10.6.2: `mailman-132`
- 10.6.3–10.6.6: `mailman-132.1`
- 10.6.7–10.6.8: `mailman-132.2`

The `132.1 → 132.2` repository update is one commit. It moves the upstream
Mailman source from an expanded `mailman/` tree into
`Mailman.Bin/mailman-2.1.14.tgz` and adjusts the wrapper to extract,
configure and build that package.

## Native architecture propagation

The wrapper's default `RC_ARCHS=` is deliberately empty so XBS can provide
the requested architecture externally. It passes
`BI_RC_CFLAGS="$(RC_CFLAGS)"` to Mailman's make/install invocations.

Apple's `apple-mods.diff` makes that architecture propagation explicit in
the extracted source:

- top-level `Makefile.in`: `CFLAGS` gains `$(BI_RC_CFLAGS)`;
- `src/Makefile.in`: native Mailman CGI/mail CFLAGS gain
  `$(BI_RC_CFLAGS)`;
- `misc/Makefile.in`: bundled Python extension setup is invoked with
  `CFLAGS="$(BI_RC_CFLAGS)"`.

The rest of the Apple patch changes permissions, launch behavior and Python
runtime compatibility. It contains no `i386`, `x86_64`, PPC exclusion or
other Intel-only target selection.

## Acceptance

Mutation: **none**. The exact Snow package/wrapper is accepted as the PowerPC
working source. This is static source/build-policy reconciliation only. It
does not claim successful compilation, Python extension build, daemon
startup, mail delivery or runtime execution.

No compilation is performed on PowerPC-Darwin.org.
