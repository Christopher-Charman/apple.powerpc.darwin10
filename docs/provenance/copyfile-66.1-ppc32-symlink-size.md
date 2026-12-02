# copyfile-66.1: preserve PPC32 symlink size before narrowing

## Source and comparison

- Active source: `src/powerpc/copyfile-66.1/copyfile.c`.
- Immutable 10.6.8 source: `src/releases/10.6.8/copyfile-66.1/copyfile.c`, Git blob `6834f59d809f5e8989510fb96a683abc927e1008`, byte-identical before this change to Apple's [`copyfile-66.1`](https://github.com/apple-oss-distributions/copyfile/blob/copyfile-66.1/copyfile.c), tag commit `997b97b48eb46fd5636f251be971982e31e84356`. The repository's `source-releases/10.6.8.json` lists this tag.
- PPC-compatible predecessor: Apple's [`copyfile-42`](https://github.com/apple-oss-distributions/copyfile/blob/copyfile-42/copyfile.c), Git blob `c64d291e5ba029f4ec0db15b53a63554384608f0`, tag commit `5a64d7a6db7e935cd1c57e25e4d49574e5701fb5`. The repository's `source-releases/10.5.8.json` lists it. Its symlink branch compares the unconverted `off_t` to `SIZE_T_MAX`, preserving the width check on PPC32; that cast can misbehave on PPC64 and is not copied wholesale.

## Correction

In `copyfile_open`, the 10.6.8 symlink branch first casts `st_size` to `size_t` and then compares it with `SIZE_T_MAX`. On 32-bit PowerPC, the cast discards the high bits of Darwin's 64-bit `off_t`; the comparison is always false. The destination branch later converts the same value and adds one for a NUL byte. An input at the 32-bit boundary can therefore wrap the allocation size. Compare the nonnegative 64-bit value with `SIZE_T_MAX` **before** narrowing and reject equality as well, because the later `+ 1` requires one spare byte. The unsigned comparison also preserves valid PPC64 sizes, unlike the predecessor's cast of a 64-bit `SIZE_T_MAX` to signed `off_t`.

The exact delta is `patches/copyfile-66.1-ppc32-symlink-size.patch`. `CopyfilePPC32SymlinkSizeTests` in `tests/test_ppc_source_guards.py` pins the pristine Apple blob, verifies the exact one-line working-source delta, and checks 32-bit boundary arithmetic and the 64-bit limit. The existing `source-graph` workflow already runs that test file. No compile, link, build, or runtime test was run. Real filesystem symlink limits may prevent reaching this boundary in normal use; this is a source-level width and overflow correction, not a claim of observed hardware failure.
