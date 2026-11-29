"""Source-only guard for native-PPC malloc Rosetta zero-fill gating."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("Libc-594.9.5/gen/magazine_malloc.c")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/Libc-594.9.5-native-ppc-rosetta-zero-fill.patch"
MANIFEST = ROOT / "patches/Libc-594.9.5-native-ppc-rosetta-zero-fill.json"

INCLUDE_OLD = "#include <libkern/OSAtomic.h>\n#include <mach-o/dyld.h> /* for NSVersionOfLinkTimeLibrary() */"
INCLUDE_NEW = "#include <libkern/OSAtomic.h>\n#if defined(__ppc__) || defined(__ppc64__)\n#include <libkern/OSCrossEndian.h>\n#endif\n#include <mach-o/dyld.h> /* for NSVersionOfLinkTimeLibrary() */"

BLOCK_OLD = """#if defined(__ppc__) || defined(__ppc64__)
    /*
     * In the interest of compatibility for PPC applications executing via Rosetta,
     * arrange to zero-fill allocations as occurred by side effect in Leopard and earlier.
     */
    zeroify_scalable_zone((malloc_zone_t *)szone);
#endif"""

BLOCK_NEW = """#if defined(__ppc__) || defined(__ppc64__)
    /*
     * In the interest of compatibility for PPC applications executing via Rosetta,
     * arrange to zero-fill allocations as occurred by side effect in Leopard and earlier.
     * Native PowerPC does not require this Rosetta compatibility behavior.
     */
    IF_ROSETTA() {
        zeroify_scalable_zone((malloc_zone_t *)szone);
    }
#endif"""


class LibcNativePPCMallocRosettaTests(unittest.TestCase):
    def test_exact_pristine_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(upstream.count(INCLUDE_OLD), 1)
        self.assertEqual(upstream.count(BLOCK_OLD), 1)
        expected = upstream.replace(INCLUDE_OLD, INCLUDE_NEW, 1).replace(BLOCK_OLD, BLOCK_NEW, 1)
        self.assertEqual(working, expected)

        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "c577656a4766b334a0c8e0d6bc8dbd68c2bb4ae0")
        self.assertEqual(manifest["upstream_commit"], "7380dc7cf0fc04550c72f34d38088b4db8668f40")
        self.assertEqual(manifest["leopard_reference_commit"], "7198b93dbba0617e5927ff5a5e783f0e54ff957b")
        self.assertEqual(manifest["rosetta_discriminator_commit"], "99c11f3f90a18f35d3692ea77444b51fd972a4f4")

    def test_native_ppc_does_not_unconditionally_zeroify(self):
        working = WORKING.read_text()
        self.assertIn("#include <libkern/OSCrossEndian.h>", working)
        self.assertIn("IF_ROSETTA() {\n        zeroify_scalable_zone((malloc_zone_t *)szone);", working)
        self.assertNotIn(
            "arrange to zero-fill allocations as occurred by side effect in Leopard and earlier.\n     */\n    zeroify_scalable_zone",
            working,
        )
        self.assertIn('sysctlbyname("hw.memsize"', working)


if __name__ == "__main__":
    unittest.main()
