# lsof-42: reviewed unchanged PowerPC source

## Source identity

Apple's annotated `lsof-42` tag object is
`dfb04d9196b155e61f99dd025b683f520f1d81f2` and resolves to
`ef07980c0cfbba6f37315e556133fde5489872ba`.

The pristine Snow source and active PowerPC copy are identical:

```
src/releases/10.6.8/lsof-42  5bab7e014fedc4cb729e9056f79ba52026b69afa
src/powerpc/lsof-42           5bab7e014fedc4cb729e9056f79ba52026b69afa
```

Pinned Apple/public blobs:

- `Makefile`: `fbfdd30edea605252d0b8f0fb7aa21f3c0c9d86b`
- `lsof/Configure`: `090a4c8b886edafaa7ed8079ffc7993863e4234e`
- `lsof/dialects/darwin/libproc/machine.h`: `e0af8f73638e1259b0a56cb1d3dfe10f77aaa9f6`
- `lsof/dialects/darwin/libproc/dproc.c`: `04e8cd6bfe966b298e47d98acecfd50cb78f0771`

## Snow delta

10.6 through 10.6.2 used `lsof-41`. 10.6.3 through 10.6.8 use
`lsof-42`. The upstream 41→42 delta is one commit; the only changed file is
the Apple top-level `Makefile`.

That Makefile change adds XBS `$(CC)` and SDKROOT handling to the generated
Darwin 9 and Darwin 10 Configure branches. It does not alter lsof's Darwin
implementation source.

## Darwin 10 / PowerPC path

`lsof/Configure` maps Darwin `10.*` to `LSOF_VERS=1000`. The Apple
Makefile patches the 1000 branch to clear the unsupported marker, enable the
large-file test path, set `LSOF_CC="$(CC)"`, and add `-isysroot
$(SDKROOT)` when an SDK root is present.

The wrapper also injects the manual-page support line:

```
Mac OS X 10.[56] for Intel and PowerPC systems
```

The Darwin libproc dialect has no `__ppc__`, `__i386__`,
`__x86_64__`, or `__LP64__` source-selection branch. Nothing in the
41→42 delta narrows that path to Intel.

## Acceptance

Mutation: **none**. The exact Snow source is accepted as the PowerPC working
source for this component. This is static source/build-policy reconciliation
only; it does not claim successful compilation, lsof execution, kernel/process
inspection or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
