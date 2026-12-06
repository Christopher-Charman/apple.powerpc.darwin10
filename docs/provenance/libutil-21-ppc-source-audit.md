# libutil-21: reviewed unchanged PowerPC source

## Source identity

Apple's annotated `libutil-21` tag resolves to commit
`c73ecd1aceb1de8ee89a9f1a4c5bb1d55c2848c7`. The pristine Snow release and
active working trees are identical:
`0150d759b3132f58fbcc311af7f25af6fc80a50b`.

Pinned reviewed blobs:
- `Makefile`: `67173c8ab9ca461c02a084a3af60bc173c1a6819`
- `reexec_to_match_kernel.c`: `a617c64378dba392c90d8b2a8340a905953c992a`
- `wipefs.cpp`: `d5efc0558507ea1e7a359fa07b29c4805d4bc9dd`
- `ExtentManager.cpp`: `74d54c6c6af107493f62ad41b54ea786bfcd98e8`
- `mntopts.h`: `7fc549da15ac3455b45aa83f6156abe2dd0e0508`

The immediate predecessor is `libutil-20`, commit
`558abf636bb9bfdbc2dbef03e79bf383f6a54ff0`. Its one-commit delta to 21
changes only `mntopts.h`: it adds `MOPT_CPROTECT` and includes it in the
standard option set. That delta has no architecture behavior.

## Build-policy review

The component Makefile directly carries `$(RC_CFLAGS)` in both
`CFLAGS` and `LDFLAGS`. Apple/XBS uses `RC_CFLAGS` for architecture
flags; this repository's release sources contain the same convention across
other multi-architecture projects, including explicit `-arch` use. No
component-local Intel architecture list strips PowerPC from this path.

## CPU-width and endianness review

`reexec_to_match_kernel.c` does not enumerate x86 architectures. It obtains
the running program's `cpu_type_t` from the Mach execute header, gets the
kernel base CPU type from `host_basic_info`, ORs in `CPU_ARCH_ABI64` when
PID 0 has `P_LP64`, and requests that resulting CPU type with
`posix_spawnattr_setbinpref_np`. The algorithm therefore applies to
PowerPC/PPC64 through Mach CPU types rather than an x86 switch.

`wipefs.cpp` obtains the block count in `uint64_t`, block size in
`uint32_t`, and performs byte offsets/ranges in `off_t`.
`ExtentManager.cpp` also stores byte and block addresses in `off_t`.
The reviewed source contains no x86/PPC preprocessor implementation split or
byte-order serialization that requires a big-endian source fork.

## Acceptance

Mutation: **none**. This is static source/build-policy acceptance only. It
does not establish compilation, linkage, dylib ABI, universal-slice contents,
disk-device behavior, discard/wipe behavior, process re-exec success or
runtime compatibility.

No compilation, linking, disk I/O or execution is performed on
PowerPC-Darwin.org.
