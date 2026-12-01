"""Source-only regression for Tokend-40596 PPC32 project selection."""

import difflib
import hashlib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("Tokend-40596/Tokend.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/Tokend-40596-ppc32-project.patch"
MANIFEST = ROOT / "patches/Tokend-40596-ppc32-project.json"
OLD = '\t\t\tbuildSettings = {\n\t\t\t\tCONFIGURATION_BUILD_DIR = "$(BUILD_DIR)";'
NEW = ('\t\t\tbuildSettings = {\n'
       '\t\t\t\tARCHS = ppc;\n'
       '\t\t\t\tVALID_ARCHS = ppc;\n'
       '\t\t\t\tCONFIGURATION_BUILD_DIR = "$(BUILD_DIR)";')


class TokendPPC32ProjectTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream_bytes = UPSTREAM.read_bytes()
        blob = b"blob " + str(len(upstream_bytes)).encode() + b"\0" + upstream_bytes
        self.assertEqual(hashlib.sha1(blob).hexdigest(),
                         "989ccbe3b259f3244884793ff17fc14eacc9c13a")
        upstream = upstream_bytes.decode()
        working = WORKING.read_text()
        self.assertEqual(upstream.count(OLD), 2)
        self.assertEqual(working, upstream.replace(OLD, NEW))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"],
                         "08d3d13e82e365fec902e12259d4e0af39930716")
        self.assertEqual(manifest["upstream_commit"],
                         "28359f69a7f3c4be10effddcf83e62b360504451")
        self.assertEqual(manifest["predecessor_commit"],
                         "78516aaec9e1f533a1dbd7bf6504560fac62789c")

    def test_project_configurations_select_ppc32_without_target_override(self):
        working = WORKING.read_text()
        self.assertEqual(working.count("\n\t\t\t\tARCHS = ppc;\n"), 2)
        self.assertEqual(working.count("\n\t\t\t\tVALID_ARCHS = ppc;\n"), 2)
        self.assertEqual(working.count(NEW), 2)
        self.assertEqual(working.count("defaultConfigurationName = Deployment;"), 9)
        for identifier in ("C27AD2230987FCDC001272E0",
                           "C27AD2240987FCDC001272E0"):
            self.assertIn(f"{identifier} /*", working)
        self.assertNotIn("ARCHS_STANDARD", working)
        self.assertNotIn("ARCHS = ", working.replace("\t\t\t\tARCHS = ppc;", "").replace("\t\t\t\tVALID_ARCHS = ppc;", ""))


if __name__ == "__main__":
    unittest.main()
