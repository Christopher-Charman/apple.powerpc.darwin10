"""Source-only guard for awk-15 PPC32 executable selection."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("awk-15/awk.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/awk-15-ppc32-arch.patch"
MANIFEST = ROOT / "patches/awk-15-ppc32-arch.json"
OLD = "\t\t\t\tALWAYS_SEARCH_USER_PATHS = NO;"
NEW = OLD + "\n\t\t\t\tARCHS = ppc;"


class AwkPPC32ArchitectureTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(upstream.count(OLD), 1)
        self.assertNotIn("ARCHS =", upstream)
        self.assertEqual(working, upstream.replace(OLD, NEW, 1))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "c27440abf91bfadf7ff1ecb7191d2ad01a96ccd3")
        self.assertEqual(manifest["upstream_commit"], "2be8bcdd5673a4b25b1a4c31365894faf84530d2")

    def test_release_target_selects_ppc32(self):
        project = WORKING.read_text()
        self.assertEqual(project.count("ARCHS = ppc;"), 1)
        self.assertIn('name = "Copy files and documentation";', project)
        self.assertIn('productType = "com.apple.product-type.tool";', project)
        self.assertNotIn("ARCHS_STANDARD_32_64_BIT", project)


if __name__ == "__main__":
    unittest.main()
