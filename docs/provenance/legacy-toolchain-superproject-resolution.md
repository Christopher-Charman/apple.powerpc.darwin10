# Legacy compiler/toolchain superproject pins: Snow toolchain closure

## Release transition

The archived Darwin 10.6.8 superproject retains eight older compiler, debugger, C++ runtime and curses pins. They are historical toolchain lineage, not eight missing Snow source projects.

Apple's own release manifests make the boundary clear. Leopard 10.5.8 still selected `gcc_42`, `gcc_os`, `gccfast`, `gdbforcw`, and `libstdcxx_SUPanWheat`. Snow 10.6 removes those projects and selects the current compiler/debugger/runtime stack:

- `gcc-5646` (GCC 4.2.1);
- `llvmgcc42-2118` (LLVM-GCC 4.2.1);
- `gdb-1344`;
- `libstdcxx-39` and, by 10.6.8, `libstdcxx_40-5`;
- `ncurses-27` (ncurses 5.7, ABI 5.4).

`gcc_legacy`, `gcc_os_35`, and `old_ncurses` had already fallen out of the 10.5.8 release selection.

## Historical generations

The pinned old compiler sources identify their own generations:

- `gcc_legacy`: GCC 2.95.2;
- `gcc_os`: GCC 3.3, Apple build 1823;
- `gcc_os_35`: GCC 3.5.0, Apple build 3506;
- `gccfast`: GCC 3.3-fast, Apple build 1626;
- `gcc_42`: GCC 4.2.1;
- `old_ncurses`: ncurses 5.2.

The official Snow GCC and LLVM-GCC trees both report GCC 4.2.1 and retain Darwin PowerPC back ends. The canonical tree has already restored Snow-specific PowerPC/PPC64 compiler behavior where source review demonstrated it was needed, including the llvmgcc42 Darwin 10 PPC64 multilib path.

## libstdcxx_SUPanWheat continuity

Snow's `libstdcxx-39/Makefile` explicitly retains:

`ifeq ($(RC_ProjectName),libstdcxx_SUPanWheat)`

and the associated Darwin 7 / Mac OS X 10.3.9 SDK compatibility build. The old standalone `libstdcxx_SUPanWheat-16` project therefore survives as a named compatibility mode inside the current Snow libstdc++ source rather than as a separate active component.

## old_ncurses continuity

The historical `old_ncurses-1` tree is ncurses 5.2. Snow's `ncurses-27` builds ncurses 5.7 while deliberately retaining ABI version 5.4 and is already source-audited for PowerPC. The older tree is retained as lineage evidence, not a second Snow curses implementation.

## Resolution

These eight superproject pins are classified as historical toolchain generations covered or retired by the official Snow toolchain. No old source generation is copied into `src/powerpc/` merely because its gitlink remains in the archived superproject.

This does **not** forbid using older compiler source as a donor if a specific PowerPC build failure later proves that Snow's selected compiler generation lost a required implementation. Such a donor restoration must be source-delta-driven and separately justified. The current closure only says the old project names are not independent 10.6.8 build members.

## Validation boundary

This is source/toolchain graph closure. It does not claim that the Snow compilers, debugger, libstdc++, or ncurses have been built or executed. Native compilation remains deferred to the owner-controlled PowerPC homelab stage.
