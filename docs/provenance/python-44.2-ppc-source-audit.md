# python-44.2: reviewed unchanged PowerPC Snow source

Apple's annotated `python-44.2` tag object is
`8433c11b2ac66b48b420dc4c0edf994ef4deaa23`, resolving to commit
`2f92c2b8c1dfeb9ed9cbe5f4b5a647cf1deac957`.

Snow progresses from `python-44` (10.6–10.6.2), to `python-44.1`
(10.6.3–10.6.4), then `python-44.2` from 10.6.5 through 10.6.8. The
pristine and active final trees are identical at
`b36102e2b19c49c5b394f2a9185e6ac7bcfbae72`.

## Multi-version architecture policy

The top wrapper derives
`RC_CFLAGS = $(foreach A,$(RC_ARCHS),-arch $(A))` and passes the selected
`RC_ARCHS` into the Python 2.5 and 2.6 sub-builds.

Python 2.6 retains the selected architecture union from XBS and `tconf`:
`defarchflags` is formed from every matching architecture. Python 2.5 is
intentionally narrower for legacy compatibility and filters only names ending
in `64`; this preserves 32-bit `ppc` while excluding `ppc64` and
`x86_64`.

Both versions patch distutils `sysconfig.py` so `ARCHFLAGS` is appended to
compiler flags, linker flags and `LDSHARED` when not already present. Both
also remove the old configure-time host-only architecture restriction,
allowing the Apple universal-build policy to control architecture selection.

## 44.1 to 44.2 delta

The final Snow update is one upstream commit. The only GNUmakefile changes add
integer-overflow security patches:

- Python 2.5 adds the rgbimg and audioop CVE patch sets.
- Python 2.6 adds the audioop CVE patch set.

Static inspection finds no Intel/PPC selector in those final security patches;
the architecture policy above is unchanged by the 44.2 update.

Pinned blobs:

- top `Makefile`: `143e2fcfe67009ca1136f7ead65a390c3f723612`
- 2.6 `GNUmakefile`: `7d87cfa7fcc6acfe2a3d194974d89a8ae3013095`
- 2.5 `GNUmakefile`: `5362405a013445dc902032ba1d00b5ddbbe46971`
- shared `fix/sysconfig.py.ed`: `c61d1ef33be87fcbb5692ca11f47db5507714c9a`
- shared `fix/configure.in.ed`: `a0058facefafa7630142d7fb30f148010c9489e0`
- 2.5 rgbimg CVE patch: `f11879be5eb9f83a7d9da1decb2a1289be349b54`
- 2.5 audioop CVE patch: `769c0d2aaca2566925b596fa7ca1b31688b7c410`
- 2.6 audioop CVE patch: `5cf211a481589085e98895aca2f28da0be995b78`

Mutation: **none**. Acceptance preserves the intentional 2.5 32-bit
compatibility boundary while retaining the 2.6 PowerPC/64 universal path.
This is static source/build-policy review only; no compilation, extension
build, interpreter execution or runtime validation was performed.

No compilation is performed on PowerPC-Darwin.org.
