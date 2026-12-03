"""Source-only guard for the gpt-7 PowerPC Xcode target."""

import difflib
import hashlib
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
REL = Path("gpt-7/gpt.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / REL
WORKING = ROOT / "src/powerpc" / REL
PATCH = ROOT / "patches/gpt-7-ppc32-target.patch"
TARGET_CONFIGS = (
    "60E856EF0B5D518E00817AFD",  # Development
    "60E856F00B5D518E00817AFD",  # Deployment
    "60E856F10B5D518E00817AFD",  # Default
)
ARCH_SETTINGS = "\t\t\t\tARCHS = ppc;\n\t\t\t\tVALID_ARCHS = ppc;\n"
APPLE_PROJECT_BLOB = "ce034060670cefd280a0c1f0a931a418cceae728"


class GPTPowerPCTargetTests(unittest.TestCase):
    def test_exact_source_delta_and_pristine_apple_project(self):
        original = UPSTREAM.read_bytes()
        self.assertEqual(
            hashlib.sha1(b"blob " + str(len(original)).encode() + b"\0" + original).hexdigest(),
            APPLE_PROJECT_BLOB,
        )
        expected = original.decode()
        for config in TARGET_CONFIGS:
            start = expected.index("\t\t" + config + " /* ")
            marker = "\t\t\tbuildSettings = {\n"
            position = expected.index(marker, start) + len(marker)
            expected = expected[:position] + ARCH_SETTINGS + expected[position:]
        self.assertEqual(WORKING.read_text(), expected)
        self.assertEqual(expected.count("\t\t\t\tARCHS = ppc;"), 3)
        self.assertEqual(expected.count("\t\t\t\tVALID_ARCHS = ppc;"), 3)

    def test_exact_reviewable_patch(self):
        expected_patch = "".join(difflib.unified_diff(
            UPSTREAM.read_text().splitlines(keepends=True),
            WORKING.read_text().splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(REL),
            tofile="b/src/powerpc/" + str(REL),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)


if __name__ == "__main__":
    unittest.main()
