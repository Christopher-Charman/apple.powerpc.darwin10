"""Source-only guard for DirectoryService framework PPC Development restoration."""

import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
PROJECT = ROOT / "src/powerpc/DirectoryService-621.12/DirectoryService.xcodeproj/project.pbxproj"
PRISTINE = ROOT / "src/releases/10.6.8/DirectoryService-621.12/DirectoryService.xcodeproj/project.pbxproj"
PATCH = ROOT / "patches/DirectoryService-621.12-framework-dev-ppc.patch"
MANIFEST = ROOT / "patches/DirectoryService-621.12-framework-dev-ppc.json"
OLD = 'ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'


def config_block(text: str, config_id: str) -> str:
    start = text.index(f"\t\t{config_id} /*")
    end = text.index("\n\t\t};", start)
    return text[start:end]


class DirectoryServiceFrameworkPowerPCTests(unittest.TestCase):
    def test_named_framework_development_configs_select_ppc(self):
        text = PROJECT.read_text()
        for config_id in ("6195743108D09447004DC9A3", "6195749908D09447004DC9A3"):
            block = config_block(text, config_id)
            self.assertIn("ARCHS = ppc;", block)
            self.assertNotIn(OLD, block)

    def test_no_plain_intel_standard_selectors_remain(self):
        text = PROJECT.read_text()
        self.assertEqual(text.count(OLD), 0)
        for config_id in (
            "6BCE3C710EA2C0F000FC0708",
            "6BCE3C720EA2C0F000FC0708",
            "6BCE3C730EA2C0F000FC0708",
        ):
            block = config_block(text, config_id)
            self.assertIn("PRODUCT_NAME = membershipTests;", block)
            self.assertIn("ARCHS = ppc;", block)

    def test_pristine_and_existing_daemon_evidence_are_preserved(self):
        pristine = PRISTINE.read_text()
        working = PROJECT.read_text()
        self.assertGreaterEqual(pristine.count(OLD), 5)
        self.assertIn('VALID_ARCHS = "i386 x86_64 ppc";', working)
        self.assertIn("6195752808D09448004DC9A3 /* Default */", working)
        daemon = config_block(working, "6195752808D09448004DC9A3")
        self.assertIn("ARCHS = ppc;", daemon)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "f29ae461575b52e3061d6178d9ee34e15cb14acd")
        self.assertEqual(manifest["working_base_blob_sha"], "9666540ff1e2dca372983af66cf4c2c54f19d4b2")
        self.assertEqual(manifest["upstream_commit"], "efdac78d65018f461adea259d24fd132c4a5109d")
        self.assertEqual(manifest["leopard_reference_commit"], "310ba8e5163716c60b6bc3737c07c441326b5109")
        patch = PATCH.read_text()
        self.assertIn("6195743108D09447004DC9A3", patch)
        self.assertIn("6195749908D09447004DC9A3", patch)


if __name__ == "__main__":
    unittest.main()
