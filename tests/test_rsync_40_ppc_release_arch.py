"""Source-only guard for rsync-40 PowerPC architecture restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("rsync-40/rsync.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/rsync-40-ppc-release-arch.patch"
MANIFEST = ROOT / "patches/rsync-40-ppc-release-arch.json"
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
        self.assertEqual(manifest["source_tree_sha"], "8fbbf58f7cc51fb4fb25dbacc09a2b6f49bab52e")
        self.assertEqual(manifest["upstream_commit"], "8ef1fe1e3fc7680df681eb7076dd3cc99b2361a2")

    def test_selects_ppc(self):
        working = WORKING.read_text()
        self.assertEqual(working.count(NEW), 1)
        self.assertNotIn("ARCHS_STANDARD_32_64_BIT", working)


if __name__ == "__main__":
    unittest.main()
