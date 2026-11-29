"""Source-only guard for screen-19 PowerPC architecture restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("screen-19/screen.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/screen-19-ppc-release-arch.patch"
MANIFEST = ROOT / "patches/screen-19-ppc-release-arch.json"
OLD = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
NEW = "\t\t\t\tARCHS = ppc;"


class PowerPCArchitectureTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(upstream.count(OLD), 1)
        self.assertEqual(working, upstream.replace(OLD, NEW))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "2dd45599d05549e3080f44113074e4c3a64f57d0")
        self.assertEqual(manifest["upstream_commit"], "6f5ae52fa1edab6f0af6b9dd1df79f27121714ce")

    def test_selects_ppc(self):
        working = WORKING.read_text()
        self.assertEqual(working.count(NEW), 1)
        self.assertNotIn("ARCHS_STANDARD_32_64_BIT", working)


if __name__ == "__main__":
    unittest.main()
