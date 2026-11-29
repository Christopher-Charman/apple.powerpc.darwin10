"""Source-only guard for security_ocspd-55005 PowerPC architecture restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("security_ocspd-55005/security_ocspd.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/security_ocspd-55005-ppc-deployment-arch.patch"
MANIFEST = ROOT / "patches/security_ocspd-55005-ppc-deployment-arch.json"
OLD = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
NEW = "\t\t\t\tARCHS = ppc;"


class SecurityPowerPCArchitectureTests(unittest.TestCase):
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
        self.assertEqual(manifest["source_tree_sha"], "0602bb8a84bf4ffac9ae6506d0d6509be9f93f7e")
        self.assertEqual(manifest["upstream_commit"], "e68060dec5de88a018f2c90ce2ac0bf400389a8c")

    def test_ppc_remains_valid_and_selected(self):
        working = WORKING.read_text()
        self.assertEqual(working.count(NEW), 1)
        self.assertIn('VALID_ARCHS = "i386 ppc x86_64";', working)
        self.assertNotIn('ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";', working)


if __name__ == "__main__":
    unittest.main()
