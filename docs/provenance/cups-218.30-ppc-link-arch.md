# cups-218.30 PowerPC program link architecture

Apple's 10.6.8 release manifest selects `cups-218.30` (upstream commit
`b6626b4c97835bef293050f1b2ca6732d6eadc57`). The complete, immutable
source snapshot is `src/releases/10.6.8/cups-218.30/`, tree
`3b98029a6dbb9b9820f4b0e4f8c8092da2e255d0`. The working source was
byte-identical to that snapshot before this patch. Apple's PPC Leopard 10.5.8
release selects `cups-136.18` (commit
`8827e5db66586a3b4623d92c905d771d63709770`); the initial Snow Leopard
source is `cups-218` (commit `254894616d00a03a51a36e2873c2928be4d050ed`).
All upstream sources retain their Apple/CUPS license notices.

The Leopard `Makefile` supplied `--with-archflags="$(RC_CFLAGS)"` and its
`cups/config-scripts/cups-compiler.m4` derived `LDARCHFLAGS` from those flags,
removing only 64-bit program architectures. The 10.6.8 top-level `Makefile`
adds `--with-ldarchflags` from `getldarchflags.sh $(RC_CFLAGS)` plus
`$(PPC_FLAGS)`. The helper's comment says it passes `i386`, `ppc`, and
`x86_64`, but its case statement passes only `i386` and `x86_64`. For
`RC_CFLAGS=-arch ppc`, the helper yields no architecture flag. CUPS's
`cups-compiler.m4` uses the explicit `--with-ldarchflags` value when present,
so the program link can lose the PPC selection supplied to compilation. The
same helper defect is present in `cups-218`.

The working-source patch adds `ppc` to that existing allowlist. It preserves
the 10.6.8 CUPS implementation, 64-bit filtering, `$(PPC_FLAGS)` passthrough,
and pristine snapshot. The exact patch is
`patches/cups-218.30-ppc-link-arch.patch`; its metadata is the adjacent JSON.
The component continues to depend on CoreOSMakefiles, the CUPS library and
scheduler source, system print frameworks, and an appropriate Darwin 10 SDK.
This patch addresses the bounded PPC32 program link flag path only.

The regression test checks the exact one-line delta against the snapshot and
statically follows the Makefile, helper and CUPS configure flag handoff. It
executes no build tools. Compilation, linking, printing, and G4/G5 hardware
behavior remain unverified.
