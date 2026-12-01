# X11fonts 10.2: restore PPC32 executable selection

Target: official Apple X11fonts-10.2, commit 9de5daa6717670ada90f1a33b91fb56f7a332fa3, tree c5f3252a064147dc443d70eae26e7262cd1dd811, listed in the 10.6.8 release manifest. Source: https://github.com/apple-oss-distributions/X11fonts/tree/X11fonts-10.2. Before this change the active and pristine release trees have that exact identity. The pristine snapshot and original licenses remain unchanged.

Predecessor: official 10.5.8 X11fonts-5.1, commit 78e52d31d77179569c0d36fa6d44239c01279cc3, tree 51ba4748571ee7d962df56c37896ceb9521b8ec4. Source: https://github.com/apple-oss-distributions/X11fonts/tree/X11fonts-5.1. Its build script selects all non-64-bit RC_ARCHS entries for executable flags. Intermediate X11fonts-10.1 already has the later conditional: MACOSFORGE_RELEASE=YES selects non-64-bit entries, while the ordinary branch excludes every architecture matching ppc. X11fonts-10.2 retains that condition.

With RC_ARCHS=ppc in the ordinary branch, arch_flags_exec is empty. set_arch_exec() passes it into CFLAGS and LDFLAGS before font-util, encodings and font-package configuration. This is an explicit architecture-selection defect for the PPC32 source target, not evidence of a binary or runtime failure.

Correction: change only the ordinary branch filter from /ppc/ to /ppc64/. This includes ppc, retains i386 and x86_64 selections, excludes ppc64, and leaves MACOSFORGE_RELEASE=YES unchanged. The analogous X11apps correction in this repository uses the same filter. The exact release-to-working delta and source pin are in patches/X11fonts-10.2-ppc32-exec-arch.patch and its adjacent JSON manifest.

tests/test_x11fonts_ppc32_exec_arch.py checks the upstream blob, exact delta and patch, architecture filters and flag consumers. The dedicated X11fonts source workflow runs this Python source-only test. No compilation, linking, build tool, or hardware test was performed; dependency and runtime compatibility remain unverified.
