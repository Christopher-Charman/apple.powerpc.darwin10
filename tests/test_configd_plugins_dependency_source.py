"""Contract for exact Snow Leopard configd_plugins dependency materialization."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/configd_plugins-75"
MANIFEST = ROOT / "patches/configd_plugins-75-snow-source.json"

TREE = "1fe3c89ae20b91a4267965d330ffd3ef88a6be14"
COMMIT = "d33301af1af04f57c3a4c2ce0d29c95cca256333"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


class ConfigdPluginsSnowSourceTests(unittest.TestCase):
    def test_active_tree_is_exact_upstream_tree(self):
        self.assertEqual(git_object("src/powerpc/configd_plugins-75"), TREE)

    def test_snow_leopard_superproject_pins_exact_upstream_commit(self):
        self.assertEqual(
            git_object("src/apple-darwin-10.6.8/configd_plugins"),
            COMMIT,
        )

    def test_project_retains_explicit_powerpc_target(self):
        project = (ACTIVE / "configd_plugins.pbproj/project.pbxproj").read_text(
            encoding="latin-1"
        )
        self.assertIn("name = configd_plugins_ppc;", project)
        self.assertIn('PRODUCT_NAME = "PPC only";', project)
        self.assertIn('productName = "PPC only";', project)

    def test_interface_namer_retains_ppc_specific_behavior(self):
        text = (ACTIVE / "InterfaceNamer.bproj/ifnamer.c").read_text(
            encoding="latin-1"
        )
        self.assertIn("#if defined(__ppc__)", text)
        self.assertIn("next_unit = 1; /* reserve 0 for primary ethernet */", text)

    def test_executable_helper_modes_are_preserved(self):
        listing = subprocess.check_output(
            ["git", "ls-tree", "-r", "HEAD", "src/powerpc/configd_plugins-75/Kicker.bproj"],
            cwd=str(ROOT),
            universal_newlines=True,
        )
        self.assertIn("100755 blob", listing)
        self.assertIn("Kicker.bproj/enable-network", listing)
        self.assertIn("Kicker.bproj/set-hostname", listing)

    def test_manifest_pins_identity_and_no_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["snow_leopard_gitlink_commit"], COMMIT)
        self.assertFalse(manifest["release_manifest_member"])
        self.assertEqual(manifest["mutation"], "none")


if __name__ == "__main__":
    unittest.main()
