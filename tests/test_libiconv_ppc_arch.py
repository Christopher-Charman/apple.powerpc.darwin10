"""Source-only guard for libiconv-30 PowerPC architecture restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("libiconv-30/BSD.xcconfig")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PROJECT = ROOT / "src/powerpc/libiconv-30/libiconv.xcodeproj/project.pbxproj"
PATCH = ROOT / "patches/libiconv-30-ppc-arch.patch"
MANIFEST = ROOT / "patches/libiconv-30-ppc-arch.json"
OLD = "ARCHS = $(ARCHS_STANDARD_32_64_BIT);"
NEW = "ARCHS = ppc;"


class LibiconvPowerPCArchitectureTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(upstream.count(OLD), 1)
        self.assertEqual(working, upstream.replace(OLD, NEW, 1))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "c472d4048e963885829046356260b0fabdbec717")
        self.assertEqual(manifest["upstream_commit"], "1ba549ed0e68e7dd0eb741ae5084a26eacf7eafc")

    def test_project_consumes_ppc_shared_config(self):
        working = WORKING.read_text()
        project = PROJECT.read_text()
        self.assertIn(NEW, working)
        self.assertNotIn(OLD, working)
        self.assertIn("baseConfigurationReference = 5976A9A81007C0EF000AD30B /* BSD.xcconfig */;", project)
        self.assertNotIn("ARCHS_STANDARD_32_64_BIT", project)


if __name__ == "__main__":
    unittest.main()
