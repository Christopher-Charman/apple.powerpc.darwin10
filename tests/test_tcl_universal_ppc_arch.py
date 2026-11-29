"""Guard Tcl-87 universal PowerPC architecture restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("tcl-87/tcl/tcl/macosx/Tcl.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/tcl-87-universal-ppc-arch.patch"
MANIFEST = ROOT / "patches/tcl-87-universal-ppc-arch.json"
OLD = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
NEW = '\t\t\t\tARCHS = "i386 x86_64 ppc ppc64";'
CFLAGS = '\t\t\t\tCFLAGS = "-arch i386 -arch x86_64 -arch ppc -arch ppc64 $(CFLAGS)";'


class TclUniversalPowerPCTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(upstream.count(OLD), 5)
        self.assertEqual(upstream.count(CFLAGS), 5)
        self.assertEqual(working, upstream.replace(OLD, NEW))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

    def test_universal_archs_match_explicit_cflags(self):
        working = WORKING.read_text()
        self.assertEqual(working.count(NEW), 5)
        self.assertEqual(working.count(CFLAGS), 5)
        self.assertNotIn('ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";', working)
        self.assertGreaterEqual(working.count("ARCHS = ppc;"), 2)

    def test_provenance(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "8f3ae7a14805d0e2d0013aa87b443183fc49b719")
        self.assertEqual(manifest["upstream_commit"], "ebda5d20e96b1e1693bf5fd7fa12b2d6ff473c9f")


if __name__ == "__main__":
    unittest.main()
