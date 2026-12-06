# libstdcxx_40-5: reviewed unchanged PowerPC source

## Source identity

Apple's annotated `libstdcxx_40-5` tag resolves to commit
`082bd999c22f62674ebd803bac3e2657c596075e`. The exact 10.6.8 release
snapshot and the active PowerPC copy are the same Git tree:

```
src/releases/10.6.8/libstdcxx_40-5  498ad57eb47cf7a9776263bd1fa6e14fe8d84d39
src/powerpc/libstdcxx_40-5           498ad57eb47cf7a9776263bd1fa6e14fe8d84d39
```

The reviewed Apple/public blobs also match the repository snapshot:
`Makefile` `1099a9f179166cbd8038e46f99b62f7e7380bf58`,
`GNUSource.make` `d63907474c1f7ddf8ee564e13d70985d84140182`,
`rs6000/t-darwin8` `873da5deadc9896778d5cbee7cadcc6cde95225a`, and
`rs6000/t-darwin` `74ded0f279324cb8ad1e17a6a0d628d67ed5b14e`.

## PowerPC architecture path

The component's `Makefile` passes `--disable-multilib`, but this does not
suppress the PowerPC64 slice in Apple's release-control wrapper. The same
Makefile passes `--host` and `--target` from the current shell `arch`.
`GNUSource.make` iterates every member of `RC_ARCHS` separately for
configure, build and install, creates per-architecture install roots, and then
runs `merge-lipo` over those roots.

The component's post-install logic independently confirms the intended
PowerPC64 product path:

- it searches `ppc64` and `x86_64` architecture-specific library
  directories and merges their libraries into the final output;
- it preserves header directories for `powerpc`, `powerpc64`, `i686`
  and `x86_64`;
- it creates the `powerpc/.../ppc64` header link to the
  `powerpc64-apple-darwin...` directory;
- the rs6000 Darwin config exports `libgcc-ppc64.ver`.

The embedded GCC `rs6000/t-darwin8` file contains commented generic
`MULTILIB_OPTIONS = m64` / `MULTILIB_DIRNAMES = ppc64` lines. Those
generic GCC multilib declarations are not the mechanism used by this Apple
component: the outer wrapper deliberately configures each requested
architecture separately with `--disable-multilib`.

## Contrast with libstdcxx-39

The already-reconciled `libstdcxx-39` required removal of Apple's applied
`noppc64.patch` suppression. `libstdcxx_40-5` has no `noppc64.patch`
anywhere in its component tree or applied `AEP_Patches` list. Its Snow
wrapper already retains the per-architecture PPC64 composition path, so
copying the `libstdcxx-39` mutation here would be incorrect.

## Acceptance

Mutation: **none**. The exact Snow source is accepted as the PowerPC working
source for this component. This is static source/build-policy reconciliation
only. It does not claim a successful compiler invocation, library build,
link, universal-binary inspection, ABI validation or runtime execution.

No compilation or linking is performed on PowerPC-Darwin.org.
