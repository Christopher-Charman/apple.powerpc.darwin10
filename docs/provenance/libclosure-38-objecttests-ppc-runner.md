# libclosure-38 object-test runner: PowerPC architecture selection

Apple's `libclosure-38` is the exact 10.6.8 source (`bbad697601d83d19ecc2a830103409d00c62cd06`; tree `431a7849ba34cd6526c332fe3fe70d544a405dcb`). The immutable `src/releases/10.6.8/libclosure-38/` snapshot and the official Apple tag have the same tree object. Apple publishes no earlier libclosure tag; the related Snow `objc4-437.3` source retains PowerPC Objective-C/GC paths, including `runtime/Auto.subproj/objc-auto-ppc.s`. This is compatibility context, not a claim that the test suite runs.

The original `objectTests/makefile` already requests `-arch ppc` when creating the libclosure and Libsystem test roots, but its optional local `testfilerunner` recipe only includes `i386` and `x86_64`. More consequentially, `testfilerunner.m` generates only those two Intel `-arch` values for every test, even when executed on PowerPC. The generated command would compile an Intel test binary on a PPC host.

The working tree adds `ppc` and `ppc64` slices to the optional runner recipe. Its command generator now chooses `ppc`/`ppc64` for PowerPC builds and retains the original Intel choices elsewhere. `Do64` keeps its existing 32/64 meaning. The change is limited to these two test-source files; `runtime.c`, `data.c`, public/private headers and the release snapshot remain untouched. The exact working-source delta is `patches/libclosure-38-objecttests-ppc-runner.patch`, with pristine blob hashes in the adjacent JSON manifest.

`tests/test_libclosure_objecttests_ppc_runner.py` checks the exact source delta, upstream blob hashes, architecture routing and source-only CI registration. No compile, link, build or runtime test was performed. PPC compiler, ObjC GC, framework and hardware behavior remain unverified.
