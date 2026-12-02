# clang-23: include the PowerPC LLVM target in the Snow Leopard working source

## Source identity and comparison

The active `src/powerpc/clang-23/Makefile` initially matched the immutable Apple 10.6.8 `src/releases/10.6.8/clang-23/Makefile` byte for byte (Git blob `6c94be13e84316bcfc1cbd99692d0c741c7070e2`). The official [Apple clang-23 tag](https://github.com/apple-oss-distributions/clang/tree/clang-23) resolves to commit `a265d2d03d654df8c0ad431717a7b53196e44f33`; its Makefile has the same x86-only selector. The source carries the University of Illinois Open Source License in `clang/LICENSE.TXT` and the Clang license in `clang/tools/clang/LICENSE.TXT`.

Apple's immediately preceding published [llvmCore-2118](https://github.com/apple-oss-distributions/llvmCore/tree/llvmCore-2118) (commit `46d522508823ce24bf5c24be01c8668a7d8021e7`) already has a PowerPC target selector and a PPC Mach-O writer. The bundled LLVM in clang-23 retains that PowerPC backend, while its `configure` maps `--enable-targets=powerpc` to `PowerPC`. Clang's target descriptions include Darwin PPC32 and PPC64. This is source compatibility evidence, not a claim that a PPC Clang executable has been built or qualified.

## Correction

The release Makefile passes `--enable-targets=x86`, so LLVM's configured target set excludes PowerPC even though the target source exists. The working Makefile now passes `--enable-targets=x86,powerpc`. The existing x86 target remains selected. The [exact one-line patch](../../patches/clang-23-ppc-llvm-target.patch) applies only to the working tree; the 10.6.8 snapshot remains pristine.

The package's `clang-only` target includes LLVM libraries and `tools/clang`, so target selection affects the compiler source produced by this package. The Clang 23 driver still selects `Darwin_GCC` for PPC and defaults to Clang compilation only for i386 and x86_64. This change does not enable PPC as a default Clang driver architecture. The bundled PPC Mach-O writer also contains a FIXME for 64-bit vanilla relocations, so PPC64 object emission remains unqualified.

## Source-only verification and limits

Run `python3 -m unittest discover -s tests -p 'test_clang_23_ppc_llvm_target.py' -v`. The test checks the exact delta against the pristine release file, the configure target mapping, and the retained PPC backend/frontend and GCC fallback source. No configure script, compiler, linker, build tool, or target binary is executed. PPC32/PPC64 compilation, link, ABI, installation, and hardware behavior remain untested.
