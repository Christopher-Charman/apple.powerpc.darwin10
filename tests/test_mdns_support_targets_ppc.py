"""Source-only guard for mDNSResponder-258.21 PPC support targets."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("mDNSResponder-258.21/mDNSMacOSX/mDNSResponder.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/mDNSResponder-258.21-support-targets-ppc.patch"
MANIFEST = ROOT / "patches/mDNSResponder-258.21-support-targets-ppc.json"
OLD = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
NEW = "\t\t\t\tARCHS = ppc;"
CONFIG_IDS = ("D284BEE60ADD80A70027CCDF", "D284BF090ADD80B00027CCDF")


def config_block(text: str, config_id: str) -> str:
    start = text.index(f"\t\t{config_id} /* Development */ = {{")
    end = text.index("\n\t\t};", start)
    return text[start:end]


class MDNSSupportTargetPowerPCTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(upstream.count(OLD), 2)
        expected = upstream
        for config_id in CONFIG_IDS:
            block = config_block(expected, config_id)
            self.assertEqual(block.count(OLD), 1)
            expected = expected.replace(block, block.replace(OLD, NEW, 1), 1)
        self.assertEqual(working, expected)

        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

    def test_named_support_targets_select_ppc(self):
        text = WORKING.read_text()
        for config_id in CONFIG_IDS:
            block = config_block(text, config_id)
            self.assertIn(NEW, block)
            self.assertNotIn(OLD, block)
        self.assertNotIn(OLD, text)

    def test_provenance_pins(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "550d1c8e18e853a1e2ab750f020de64518631748")
        self.assertEqual(manifest["upstream_commit"], "ab368627edf73eb12d0145ddea3c6fd3b0b9ad43")
        self.assertEqual(manifest["leopard_reference_commit"], "5152298c44e32b54e45bfef9d0faada0ac06d538")


if __name__ == "__main__":
    unittest.main()
