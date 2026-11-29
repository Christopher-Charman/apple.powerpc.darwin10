"""Exact source-only guard for PowerPC architecture restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
PATCH = ROOT / "patches/xnu-1504.15.3-testserialization-ppc.patch"
MANIFEST = ROOT / "patches/xnu-1504.15.3-testserialization-ppc.json"
OLD3264 = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
OLD32 = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_BIT)";'
NEW = "\t\t\t\tARCHS = ppc;"
SPECS = [
    [
        "xnu-1504.15.3/libkern/c++/Tests/TestSerialization/test1/test1.xcodeproj/project.pbxproj",
        2,
        2
    ],
    [
        "xnu-1504.15.3/libkern/c++/Tests/TestSerialization/test2/test2.xcodeproj/project.pbxproj",
        2,
        2
    ]
]


class XNUTestSerializationPowerPCTests(unittest.TestCase):
    def test_exact_pristine_file_deltas_and_patch(self):
        expected_patch = ""
        for relative, count3264, count32 in SPECS:
            upstream = (ROOT / "src/releases/10.6.8" / relative).read_text()
            working = (ROOT / "src/powerpc" / relative).read_text()
            self.assertEqual(upstream.count(OLD3264), count3264)
            self.assertEqual(upstream.count(OLD32), count32)
            expected = upstream.replace(OLD3264, NEW).replace(OLD32, NEW)
            self.assertEqual(working, expected)
            expected_patch += "".join(difflib.unified_diff(
                upstream.splitlines(keepends=True),
                working.splitlines(keepends=True),
                fromfile="a/src/powerpc/" + relative,
                tofile="b/src/powerpc/" + relative,
            ))
        self.assertEqual(PATCH.read_text(), expected_patch)

    def test_provenance_and_no_intel_standard_selector_remains(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["upstream_commit"], "99c11f3f90a18f35d3692ea77444b51fd972a4f4")
        self.assertEqual(manifest["release_tree_sha"], "0ffff24afe52ed47d20c5a06f07a10200f89f32b")
        for relative, _, _ in SPECS:
            working = (ROOT / "src/powerpc" / relative).read_text()
            self.assertNotIn('ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";', working)
            self.assertNotIn('ARCHS = "$(ARCHS_STANDARD_32_BIT)";', working)
            self.assertIn("ARCHS = ppc;", working)


if __name__ == "__main__":
    unittest.main()
