"""Source-only guard for less-22 PowerPC architecture restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
FILES = (
    (
        Path("less-22/BSD.xcconfig"),
        "ARCHS = $(ARCHS_STANDARD_32_64_BIT);",
        "ARCHS = ppc;",
    ),
    (
        Path("less-22/less.xcodeproj/project.pbxproj"),
        '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";',
        "\t\t\t\tARCHS = ppc;",
    ),
)
PATCH = ROOT / "patches/less-22-ppc-arch.patch"
MANIFEST = ROOT / "patches/less-22-ppc-arch.json"


class LessPowerPCArchitectureTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        expected_patch = ""
        for relative, old, new in FILES:
            upstream_path = ROOT / "src/releases/10.6.8" / relative
            working_path = ROOT / "src/powerpc" / relative
            upstream = upstream_path.read_text()
            working = working_path.read_text()
            self.assertEqual(upstream.count(old), 1)
            self.assertEqual(working, upstream.replace(old, new, 1))
            expected_patch += "".join(difflib.unified_diff(
                upstream.splitlines(keepends=True),
                working.splitlines(keepends=True),
                fromfile="a/src/powerpc/" + str(relative),
                tofile="b/src/powerpc/" + str(relative),
            ))
        self.assertEqual(PATCH.read_text(), expected_patch)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "bb09b47b6a5e55dfa11f62bbd13a5bf48e3b5af5")
        self.assertEqual(manifest["upstream_commit"], "70cb480a2aeee958038dd54210806c7669f0caa9")

    def test_release_selects_ppc(self):
        bsd = (ROOT / "src/powerpc/less-22/BSD.xcconfig").read_text()
        project = (ROOT / "src/powerpc/less-22/less.xcodeproj/project.pbxproj").read_text()
        self.assertIn("ARCHS = ppc;", bsd)
        self.assertIn("\t\t\t\tARCHS = ppc;", project)
        self.assertNotIn("ARCHS = $(ARCHS_STANDARD_32_64_BIT);", bsd)
        self.assertNotIn('ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";', project)
        self.assertGreaterEqual(project.count("GCC_MODEL_TUNING = G5;"), 3)


if __name__ == "__main__":
    unittest.main()
