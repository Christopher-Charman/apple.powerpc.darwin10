"""Guard the incremental DirectoryService membershipTests PPC restoration."""

import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
PROJECT = ROOT / "src/powerpc/DirectoryService-621.12/DirectoryService.xcodeproj/project.pbxproj"
PATCH = ROOT / "patches/DirectoryService-621.12-membershiptests-ppc.patch"
MANIFEST = ROOT / "patches/DirectoryService-621.12-membershiptests-ppc.json"
CONFIG_IDS = (
    "6BCE3C710EA2C0F000FC0708",
    "6BCE3C720EA2C0F000FC0708",
    "6BCE3C730EA2C0F000FC0708",
)


def config_block(text: str, config_id: str) -> str:
    start = text.index(f"\t\t{config_id} /*")
    end = text.index("\n\t\t};", start)
    return text[start:end]


class DirectoryServiceMembershipPowerPCTests(unittest.TestCase):
    def test_membership_configs_select_ppc(self):
        text = PROJECT.read_text()
        for config_id in CONFIG_IDS:
            block = config_block(text, config_id)
            self.assertIn("PRODUCT_NAME = membershipTests;", block)
            self.assertIn("ARCHS = ppc;", block)
            self.assertNotIn("ARCHS_STANDARD_32_64_BIT", block)

    def test_previous_shipping_restorations_remain(self):
        text = PROJECT.read_text()
        for config_id in (
            "6195743108D09447004DC9A3",
            "6195749908D09447004DC9A3",
            "6195752808D09448004DC9A3",
        ):
            self.assertIn("ARCHS = ppc;", config_block(text, config_id))

    def test_incremental_provenance(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["release_tree_sha"], "f29ae461575b52e3061d6178d9ee34e15cb14acd")
        self.assertEqual(manifest["working_base_file_sha"], "60fe7060c7618bb5439e27adeb4eb5e133033ea8")
        self.assertEqual(manifest["upstream_commit"], "efdac78d65018f461adea259d24fd132c4a5109d")
        patch = PATCH.read_text()
        for config_id in CONFIG_IDS:
            # IDs are near the patch hunks in the source, while the exact delta
            # itself is the three Intel-standard selector replacements.
            self.assertIn('ARCHS = ppc;', patch)
        self.assertEqual(patch.count('+\t\t\t\tARCHS = ppc;'), 3)
        self.assertEqual(patch.count('-\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'), 3)


if __name__ == "__main__":
    unittest.main()
