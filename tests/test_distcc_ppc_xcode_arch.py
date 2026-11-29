"""Source-only guard for distcc-1607 PowerPC Xcode architecture restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("distcc-1607/distcc.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
COMMON = ROOT / "src/powerpc/distcc-1607/Common.make"
PATCH = ROOT / "patches/distcc-1607-ppc-xcode-arch.patch"
MANIFEST = ROOT / "patches/distcc-1607-ppc-xcode-arch.json"
OLD32 = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_BIT)";'
OLD3264 = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
NEW = "\t\t\t\tARCHS = ppc;"


class DistccPowerPCXcodeArchitectureTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(upstream.count(OLD32), 2)
        self.assertEqual(upstream.count(OLD3264), 3)
        expected = upstream.replace(OLD32, NEW).replace(OLD3264, NEW)
        self.assertEqual(working, expected)
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "8a0f7d2f31ae5e531b62fb9470c55bddd30e5ad5")
        self.assertEqual(manifest["upstream_commit"], "2f9200b529caaa1def113e6f7131d85816d52955")

    def test_ppc_selection_matches_retained_make_contract(self):
        working = WORKING.read_text()
        common = COMMON.read_text()
        self.assertEqual(working.count(NEW), 5)
        self.assertNotIn("ARCHS_STANDARD_32_BIT", working)
        self.assertNotIn("ARCHS_STANDARD_32_64_BIT", working)
        self.assertIn("RC_ARCHS = ppc i386 x86_64", common)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)", common)


if __name__ == "__main__":
    unittest.main()
