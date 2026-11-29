# libgcc-13: retain Leopard compatibility directives on PPC64

## Target

Target: Apple's exact Snow Leopard `libgcc-13` source, upstream commit `d7567aadc84362a869f288fcf0bc54555db196e4`, pristine 10.6.8 tree `1b8d9722b0aebee3a8f250015e147d5138219677`. Before this change the tracked PowerPC working tree exactly matched the immutable 10.6.8 snapshot.

`libgcc-13` is the compatibility-stub project installed as `libgcc_s.10.5.dylib`. Its `stub.c` emits Darwin linker availability directives for symbols present in 10.4/10.5 libgcc but moved elsewhere in 10.6.

## PPC64 defect

The PowerPC-specific compatibility block is guarded only by:

`#if __ppc__`

Apple's own Darwin PowerPC GCC configuration does not define that macro for a 64-bit PowerPC compile. In the immutable Snow Leopard `gcc-5646/gcc/config/rs6000/darwin.h`:

- 32-bit PowerPC defines `__ppc__` when `!TARGET_64BIT`.
- 64-bit PowerPC defines `__ppc64__` when `TARGET_64BIT`.

Those macros are therefore mutually exclusive for Darwin PPC32/PPC64.

The guarded compatibility block is not a PPC32-only symbol set. Apple's immutable `gcc-5646/gcc/config/rs6000/darwin-libgcc.10.5.ver` lists every helper in the block, including the TF-mode conversion/complex helpers, `__gcc_q*` long-double helpers, and `__trampoline_setup`. The same PowerPC `t-darwin` configuration adds `libgcc-ppc64.ver`, builds `ppc64-fp.c` and `darwin-ldouble.c`, and includes the mode-independent `darwin-tramp.asm` in `LIB2FUNCS_EXTRA`.

As written, a PPC64 build of `libgcc-13` silently omits the Leopard compatibility linker directives for that entire PowerPC symbol group.

## Correction

Change only the guard to:

`#if __ppc__ || __ppc64__`

The symbol list, linker directive macros, install names, Intel branches, and pristine release snapshot remain unchanged.

Exact delta: `patches/libgcc-13-ppc64-compat-stubs.patch`; manifest: `patches/libgcc-13-ppc64-compat-stubs.json`.

`tests/test_libgcc_ppc64_compat_stubs.py` verifies the exact release-to-working delta and patch bytes, Darwin's mutually exclusive PPC macro definitions, that every symbol in the widened block is present in the Darwin 10.5 version map, and that the PowerPC multilib retains its PPC64/long-double/trampoline support sources.

This is source-only ABI restoration. No compiler build, dylib link, symbol dump, or executable test is performed on PowerPC-Darwin.org.
