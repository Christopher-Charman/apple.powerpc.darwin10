# fetchmail-31: preserve the Darwin getaddrinfo signal mask in regenerable source

## Source and comparison

Apple's [10.6.8 release manifest](https://github.com/Christopher-Charman/apple.powerpc.darwin10/blob/PowerPC/source-releases/10.6.8.json) lists `fetchmail-31`. Its official [Apple OSS tag](https://github.com/apple-oss-distributions/fetchmail/tree/fetchmail-31) is commit `21dacceef6e2f0fbd791ff47806f8a5c8ab99195`, Git tree `25b666bd389c39d59eddf007b7322f56571b60d6`. The pristine tree in `src/releases/10.6.8/fetchmail-31/` is that exact tree. The editable `src/powerpc/fetchmail-31/` tree was identical before this change. Apple's source retains fetchmail 6.3.11, its GPL notices and its bundled patch set.

The PPC-compatible predecessor is Apple's [fetchmail-30](https://github.com/apple-oss-distributions/fetchmail/tree/fetchmail-30), commit `d92b923481cb66251d8efad68615489efb78976a`, the release member in both the 10.5.8 and 10.6.0 manifests. It bundles fetchmail 6.3.8. Its `files/configure.diff` removes `darwin9*` from the generated `configure` signal-safety case, while its `fetchmail/configure.ac` still contains that case. The same divergence persisted in the later 6.3.11 source: Apple's `patches/getaddrinfo_signal_unsafe.diff` removes the Darwin 9 case from generated `configure`, but `configure.ac` still declares Darwin 9 `getaddrinfo` async-signal-safe.

## Defect and correction

The `GETADDRINFO_ASYNCSAFE` definition disables the SIGALRM mask in `fetchmail/fm_getaddrinfo.c`. That wrapper explicitly blocks SIGALRM around `getaddrinfo` for non-reentrant implementations, including Mac OS X. Recreating `configure` from the 10.6.8 `configure.ac` on a Darwin 9 PowerPC target can therefore undo Apple's own safety patch. Darwin 10 already takes the safe default; this correction prevents reintroduction of the unsafe assumption for the PPC-era predecessor and keeps the generated and regenerable sources consistent.

Remove only the `darwin9*` async-signal-safe case from the editable `configure.ac`. Extend Apple's existing `getaddrinfo_signal_unsafe.diff` with the matching `configure.ac` hunk so the `install_source` extraction path applies the same correction to the bundled tarball. The generated `configure`, other OS cases, fetchmail runtime code and pristine release snapshot are unchanged. No predecessor implementation is copied.

## Patch and verification

`patches/fetchmail-31-ppc-getaddrinfo-configure-source.patch` is the exact unified diff of the two edited working files against the pristine release blobs. Its JSON record pins the official source tree and before/after blob IDs. `tests/test_fetchmail_31_ppc_getaddrinfo_configure_source.py` verifies those IDs, reconstructs the exact patch, checks Apple's generated `configure` and its SIGALRM masking consumer, and verifies that the extraction patch carries the same change. The dedicated workflow runs only this Python source test. Source-level checks do not establish a PowerPC build or runtime result; no compilation, linking or build tools were used.
