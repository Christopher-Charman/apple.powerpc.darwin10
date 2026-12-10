"""Source-only guard for zlib-23.4 PowerPC Release architecture restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("zlib-23.4/zlib.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/zlib-23.4-ppc-release-arch.patch"
MANIFEST = ROOT / "patches/zlib-23.4-ppc-release-arch.json"
OLD = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
NEW = "\t\t\t\tARCHS = ppc;"


class ZlibPowerPCReleaseArchitectureTests(unittest.TestCase):
    def test_historical_pr111_patch_remains_exact(self):
        upstream = UPSTREAM.read_text()
        self.assertEqual(upstream.count(OLD), 1)
        ppc32_stage = upstream.replace(OLD, NEW, 1)
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            ppc32_stage.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "8629af342e92903696cb2748281e70dff1905f93")
        self.assertEqual(manifest["upstream_commit"], "5d9eb085df507d15bb537b217e336693f3f368a9")

    def test_final_working_tree_is_a_later_width_restoration(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertNotEqual(working, upstream.replace(OLD, NEW, 1))
        self.assertIn('ARCHS = "ppc ppc64";', working)
        self.assertNotIn("ARCHS_STANDARD_32_64_BIT", working)


if __name__ == "__main__":
    unittest.main()
