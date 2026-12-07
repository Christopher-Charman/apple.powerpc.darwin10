# llvmgcc42-2118: restore Darwin 10 PowerPC64 multilib selection

## Source identity

Apple's annotated `llvmgcc42-2118` tag object is
`175fa487b8b5b0f44900e89bd63ec3d6eb00652b` and resolves to commit
`c527628d6317cd057207729b15f744bde80defeb`.

Every Snow Leopard release manifest from 10.6 through 10.6.8 names the same
`llvmgcc42-2118` tag. The pristine 10.6.8 source tree is:

```
src/releases/10.6.8/llvmgcc42-2118  27ca0b6f5232f349777a1db57f99fc0e38cd834a
```

Before this correction the active PowerPC tree was byte-identical to that
snapshot. The reviewed Apple/public blobs match the repository snapshot:

- `GNUmakefile`: `33a9df47b9754c403c5c903be679b515206d1f4f`
- `build_gcc`: `07653590452263257f333ab4417410f34b71fe2c`
- `README.Apple`: `228cb60fceee5dd85e32d7ac22c72d881b61d3ff`
- `gcc/config.gcc`: `60c489740dc2cab78acd6a23365183eec48553e6`
- `gcc/config/rs6000/t-darwin`: `02a5a737074925e55551b6d4e080e2bf5f63c5aa`
- `gcc/config/rs6000/t-darwin8`: `2f3bb32f821afb99655a034f0c1af4e85a9a64d3`

## Incompatible Snow boundary

Apple's wrapper explicitly remains PowerPC-capable:

- `GNUmakefile` defaults `RC_ARCHS := ppc i386`;
- `README.Apple` documents `RC_ARCHS=ppc TARGETS=ppc`;
- `build_gcc` translates `ppc` to `powerpc`;
- the target is configured as `powerpc-apple-darwin<major>`;
- the install phase has a PowerPC-host branch that copies
  `lib/ppc64/libgomp.a` and `lib/ppc64/libgomp.spec`.

The rs6000 Darwin multilib fragment is equally explicit:

```
MULTILIB_OPTIONS = m64
MULTILIB_DIRNAMES = ppc64
```

However, `gcc/config.gcc` treated the 32-bit PowerPC Darwin target
differently by Darwin major:

- Darwin 8/9: adds `rs6000/t-darwin8` and `rs6000/darwin8.h`;
- Darwin 10+: added only `rs6000/darwin8.h`.

That Snow-specific omission removes the make fragment that creates the PPC64
multilib from the ordinary `powerpc-apple-darwin10` compiler, while the
outer Apple build still selects `ppc` and still contains PPC64 output
handling. For this PowerPC Snow reconstruction, that is an incompatible
source-policy change.

## Correction

The active PowerPC tree adds exactly one line to the Darwin 10+ subcase:

```
tmake_file="${tmake_file} rs6000/t-darwin8"
```

Result:

```
src/powerpc/llvmgcc42-2118  b4faf227fa75db78c8f1faea1aae4dd98031b49c
gcc/config.gcc              1dbff06576c0471197fd021874af97dd2ff737f8
```

No other source blob changes.

The separate `powerpc64-*-darwin*` configuration remains intentionally
unchanged. Its source comment says `t-darwin8` is omitted to avoid building
multilibs; that is correct for an already-64-bit target and is not the same
boundary as restoring the `m64` multilib under the ordinary 32-bit
`powerpc` target.

## Validation boundary

This is static source/build-policy reconciliation only. It establishes the
intended source graph and multilib selection. It does not claim successful
compiler bootstrap, library build, lipo merge, generated-code inspection, ABI
validation or runtime execution.

No compilation or linking is performed on PowerPC-Darwin.org.
