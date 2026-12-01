# X11misc 10.1: restore PPC32 executable selection

Target: official Apple X11misc-10.1, commit 783125bb8977157c29e65e17b6ee209bd7d75b1c, tree 872181c04b70bacb1fdf590ff26cc78477d7ca6e, in the 10.6.8 release snapshot. Source: https://github.com/apple-oss-distributions/X11misc/tree/X11misc-10.1. The working `build` file initially matched the pristine snapshot and Apple's tag exactly (Git blob e979c34694115ce1d05f747da8648812bcbf6750). The pristine snapshot, bundled module sources, and original licenses remain unchanged.

Predecessor: official X11misc-6, commit 8a4dee67f39b258f8df4235345d4049fc0280fc0, tree 2ab798f6f2ed57cf7cf9f89f11beb3e28e6e8bf1. Source: https://github.com/apple-oss-distributions/X11misc/tree/X11misc-6. Its `build` script selects all non-64-bit `RC_ARCHS` entries for executable flags, including `ppc`. The 10.1 script keeps that selection for `MACOSFORGE_RELEASE=YES`, but the ordinary branch excludes every entry matching `ppc`.

With `RC_ARCHS=ppc` and ordinary release settings, `arch_flags_exec` is empty. `set_arch_exec()` supplies this variable to both CFLAGS and LDFLAGS before the script configures gccmakedep, lndir, makedepend, xorg-sgml and xorg-docs. The source therefore omits the requested PPC32 architecture from those executable build flags; no binary or runtime failure is claimed.

Correction: change only the ordinary branch filter from `/ppc/` to `/ppc64/`. This selects PPC32, retains existing i386 and x86_64 selections, excludes PPC64 from the executable flags, and leaves `MACOSFORGE_RELEASE=YES` unchanged. The same bounded correction is present in this repository's X11apps and X11fonts working sources. The exact one-line delta and upstream pin are in `patches/X11misc-10.1-ppc32-exec-arch.patch` and its JSON manifest.

`tests/test_x11misc_ppc32_exec_arch.py` checks the release blob, exact source delta, patch and manifest, architecture filters, and flag consumers. The dedicated X11misc workflow runs that Python source-only test. No compilation, linking, build tools, or hardware tests were run. Dependency and runtime compatibility remain unverified.
