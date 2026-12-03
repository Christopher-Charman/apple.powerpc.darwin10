# gnumake-126.2 Darwin `posix_spawn` descriptor correction

## Source and scope

- Exact 10.6.8 member: Apple `gnumake-126.2`, upstream commit `7d53a94d5630b6e317bea188deb66ff6415e7c33` at https://github.com/apple-oss-distributions/gnumake/tree/gnumake-126.2. The unmodified `make/job.c` blob is `eeafe3d29d1288cc0380f8efd750403098c2b2dc` in Apple upstream, `src/releases/10.6.8/`, and the prior `src/powerpc/` working source.
- PPC-compatible comparison: Apple `gnumake-119`, commit `6fd6bb59be02834fef5790463938ea9b540e1225` at https://github.com/apple-oss-distributions/gnumake/tree/gnumake-119. Its `vfork` child path closes nonrecursive jobserver descriptors and routes `bad_stdin` to fd 0. Apple `gnumake-126.1` already contains the faulty `posix_spawn` conditions; this is not a 126.2-only regression.
- The working 126.2 `Makefile` defines `USE_POSIX_SPAWN` through `Extra_CC_Flags`; Apple's `PR-5071266.patch` introduced the affected branch. This change is architecture-neutral C behavior required by the active PowerPC Darwin make tool. It changes no release snapshot, Apple patch text, or other component.

## Defect and correction

The four `fstat(fd, &stat)` conditions in `start_job_command` were true only on failure. An open descriptor returns zero, so valid jobserver read/write/duplicate descriptors were not closed for nonrecursive children, and the valid broken-pipe `bad_stdin` was not duplicated onto fd 0 for a child without `good_stdin`. The latter could allow a parallel recipe to consume the invoking terminal's input. The correction checks `fstat(...) == 0` on all four actions. Existing `COMMANDS_RECURSE`, `fd >= 0`, and `good_stdin` guards remain intact. A failed `fstat` still skips the action.

The exact working source delta is `patches/gnumake-126.2-ppc-posix-spawn-fds.patch`. The component's `patches/PPC-posix-spawn-fds.patch` is appended to `AEP_Patches` after Apple's patches so `install_source` reconstructs the same `job.c` from the bundled GNU 3.81 archive. The patch only changes the four conditions.

## Verification boundary

`tests/test_gnumake_ppc_posix_spawn_fds.py` checks exact source differences, descriptor guards, recipe order and patch equality against the immutable 10.6.8 snapshot. This is static source validation only. No compile, link, build, recipe execution or hardware behavior has been checked; descriptor behavior on a running PowerPC Darwin 10.6.8 system remains unverified.
