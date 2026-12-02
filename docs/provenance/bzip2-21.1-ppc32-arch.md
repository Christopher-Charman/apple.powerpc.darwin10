# bzip2-21.1 PPC32 project architecture

## Provenance and comparison

Apple's Mac OS X 10.6.8 release manifest names `bzip2-21.1`. Its [public tag](https://github.com/apple-oss-distributions/bzip2/tree/bzip2-21.1) is commit `a015929f76dd0d2135fd52a86b186ac7c32d4d0f`, tree `7b2c76c69513b83eb8eb23b3843d5fc1a92881ef`. Both the immutable `src/releases/10.6.8/bzip2-21.1/` snapshot and the pre-patch `src/powerpc/bzip2-21.1/` working tree matched that exact tree (58 files).

The 10.5.8 release member was Apple `bzip2-16.5`; its xbs Makefile retained the 32-bit PowerPC slice when stripping `ppc64` and `x86_64`. The closer [Apple `bzip2-21` tag](https://github.com/apple-oss-distributions/bzip2/tree/bzip2-21), commit `11b9ce78f554d5298fb095f2fefb79c52a056c7b`, has byte-identical Xcode project metadata. Apple's only `21` to `21.1` source delta is a seven-line `bzip2/decompress.c` guard against RUNA/RUNB count overflow. That guard remains unchanged.

## Correction

The 10.6.8 Xcode project has one project-level `Release` configuration and no architecture setting. Its four native products are `libbz2.dylib`, `libbz2.a`, `bzip2`, and `bzip2recover`; their Release configurations contain no architecture override. The PowerPC working project now sets `ARCHS = ppc` and `VALID_ARCHS = ppc` in that shared configuration. This makes selection and validity explicit for all four products under the reconstructed PPC32 source tree. It makes no PPC64 claim.

The exact two-line delta is `patches/bzip2-21.1-ppc32-arch.patch`; its pinned source and rationale are in `patches/bzip2-21.1-ppc32-arch.json`. No C source, script, license, or release snapshot is changed.

## Source-only verification and limits

Run `python3 -m unittest discover -s tests -p 'test_bzip2_ppc32_arch.py' -v`. The test checks the exact snapshot-to-working delta and patch, project-level inheritance without target overrides, the pinned upstream identity, and preservation of the `21.1` decompressor guard. The dedicated CI workflow runs only this Python source test. Compilation, linking, Mach-O inspection, installation and runtime behavior remain unverified under the session's no-compilation constraint.
