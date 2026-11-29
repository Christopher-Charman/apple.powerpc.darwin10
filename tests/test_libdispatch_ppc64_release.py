"""Source-only guard for libdispatch-84.5.5 PPC/PPC64 Release restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("libdispatch-84.5.5/libdispatch.xcodeproj/project.pbxproj")
PRISTINE = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/libdispatch-84.5.5-ppc-ppc64-release.patch"
MANIFEST = ROOT / "patches/libdispatch-84.5.5-ppc64-release.json"

OLD = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
NEW = '\t\t\t\tARCHS = "ppc ppc64";'


class LibdispatchPPC64ReleaseTests(unittest.TestCase):
    def test_exact_pristine_release_delta(self):
        pristine = PRISTINE.read_text()
        working = WORKING.read_text()

        self.assertEqual(pristine.count(OLD), 1)
        self.assertEqual(working, pristine.replace(OLD, NEW, 1))

        expected = "".join(difflib.unified_diff(
            pristine.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "c5b42ddb7f3106cd0cdb7a4a664e5603f1e7cbd2")
        self.assertEqual(manifest["upstream_commit"], "72538b442a5112614507196d8d7ef94787f362b6")

    def test_non_x86_runtime_paths_exist(self):
        hw = (ROOT / "src/powerpc/libdispatch-84.5.5/src/hw_shims.h").read_text()
        sem = (ROOT / "src/powerpc/libdispatch-84.5.5/src/semaphore.c").read_text()
        os_shims = (ROOT / "src/powerpc/libdispatch-84.5.5/src/os_shims.h").read_text()
        time = (ROOT / "src/powerpc/libdispatch-84.5.5/src/time.c").read_text()
        source = (ROOT / "src/powerpc/libdispatch-84.5.5/src/source.c").read_text()

        self.assertIn("#define dispatch_atomic_barrier()\t__sync_synchronize()", hw)
        self.assertIn("dispatch_atomic_dec(&dsema->dsema_value)", sem)
        self.assertIn("dispatch_atomic_inc(&dsema->dsema_value)", sem)
        self.assertIn("pthread_setspecific(k, v)", os_shims)
        self.assertIn("pthread_getspecific(k)", os_shims)
        self.assertIn("__int128_t big_tmp", time)
        self.assertIn("__uint128_t tmp", source)

    def test_blocks_and_compiler_dependencies_are_width_aware(self):
        block_make = (ROOT / "src/powerpc/libclosure-38/Makefile").read_text()
        block_hdr = (ROOT / "src/powerpc/libclosure-38/Block_private.h").read_text()
        block_runtime = (ROOT / "src/powerpc/libclosure-38/runtime.c").read_text()
        libgcc_ver = (ROOT / "src/powerpc/gcc-5646/gcc/libgcc-std.ver").read_text()

        self.assertIn("CFLAGS +=\t$(RC_CFLAGS)", block_make)
        self.assertIn("unsigned long int size;", block_hdr)
        self.assertIn("void (*invoke)(void *, ...);", block_hdr)
        self.assertIn("#if 0\nstatic unsigned long int latching_incr_long", block_runtime)
        self.assertIn("__multi3", libgcc_ver)
        self.assertIn("__udivti3", libgcc_ver)


if __name__ == "__main__":
    unittest.main()
