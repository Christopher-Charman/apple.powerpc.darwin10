"""Contract for exact Snow Leopard IOI2CFamily source materialization."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/IOI2CFamily-111.0.2"
DONOR = ROOT / "src/releases/10.5.8/IOI2CFamily-111.0.2"
PROJECT = ACTIVE / "IOI2CFamily.xcodeproj/project.pbxproj"
MANIFEST = ROOT / "patches/IOI2CFamily-111.0.2-snow-source.json"

TREE = "fd6506dace2f0886ec3e83d994fc3e44bba7e3c8"
COMMIT = "7e0cc3f7e809668d5ec44d360b6e8974348b7537"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


class IOI2CFamilySnowSourceTests(unittest.TestCase):
    def test_active_and_recovered_trees_are_identical(self):
        self.assertEqual(
            git_object("src/powerpc/IOI2CFamily-111.0.2"),
            TREE,
        )
        self.assertEqual(
            git_object("src/releases/10.5.8/IOI2CFamily-111.0.2"),
            TREE,
        )

    def test_snow_leopard_superproject_pins_same_upstream_commit(self):
        self.assertEqual(
            git_object("src/apple-darwin-10.6.8/IOI2CFamily"),
            COMMIT,
        )

    def test_project_is_explicitly_powerpc_only(self):
        text = PROJECT.read_text(encoding="latin-1")
        self.assertEqual(text.count("VALID_ARCHS = ppc;"), 18)
        for product in (
            "PRODUCT_NAME = IOI2C;",
            "PRODUCT_NAME = IOI2CFamily;",
            "PRODUCT_NAME = IOI2CControllerPMU;",
            "PRODUCT_NAME = IOI2CControllerSMU;",
            "PRODUCT_NAME = IOI2CControllerPPC;",
            "PRODUCT_NAME = IOI2CUserLib.a;",
        ):
            self.assertIn(product, text)

    def test_manifest_pins_identity_and_no_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], TREE)
        self.assertEqual(manifest["snow_leopard_gitlink_commit"], COMMIT)
        self.assertEqual(manifest["upstream_commit"], COMMIT)
        self.assertEqual(manifest["mutation"], "none")


if __name__ == "__main__":
    unittest.main()
