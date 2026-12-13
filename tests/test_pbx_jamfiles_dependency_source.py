"""Contract for the exact Snow Leopard pbx_jamfiles dependency source."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/pbx_jamfiles-874"
MANIFEST = ROOT / "patches/pbx_jamfiles-874-snow-source.json"

TREE = "f56fc0342e6814410ad596343c958905aa9db30a"
COMMIT = "a516ea779bb9aa780158afa03d5b1624a6f6a5ce"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


class PBXJamfilesSnowSourceTests(unittest.TestCase):
    def test_active_tree_is_exact_upstream_tree(self):
        self.assertEqual(git_object("src/powerpc/pbx_jamfiles-874"), TREE)

    def test_snow_leopard_superproject_pins_exact_upstream_commit(self):
        self.assertEqual(
            git_object("src/apple-darwin-10.6.8/pbx_jamfiles"),
            COMMIT,
        )

    def test_upstream_jam_rules_explicitly_retain_powerpc(self):
        compatibility = (ACTIVE / "compatibility.jam").read_text(encoding="latin-1")
        self.assertIn("ARCHITECTURES default = $(RC_ARCHS) ;", compatibility)
        self.assertIn(
            "SUPPORTED_ARCHITECTURES default = i386 ppc ppc64 x86_64 ;",
            compatibility,
        )
        self.assertIn(
            "VALID_ARCHS default = i386 ppc ppc64 x86_64 ;",
            compatibility,
        )

        files = (ACTIVE / "files.jam").read_text(encoding="latin-1")
        self.assertIn("SUPPORTED_ARCHITECTURE_FLAGS += -arch $(SUPPORTED_ARCHITECTURE) ;", files)
        self.assertIn("ARCHS += $(SUPPORTED_ARCHITECTURE) ;", files)

        process = (ACTIVE / "process.jam").read_text(encoding="latin-1")
        self.assertIn("FLAGS on $(1) = -arch $(ARCH)", process)
        self.assertIn("if $(ARCH) in ppc {", process)

    def test_manifest_pins_identity_provenance_and_no_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["snow_leopard_gitlink_commit"], COMMIT)
        self.assertEqual(manifest["upstream_commit"], COMMIT)
        self.assertEqual(
            manifest["provenance_class"],
            "snow-leopard-superproject-build-dependency",
        )
        self.assertFalse(manifest["release_manifest_member"])
        self.assertEqual(manifest["mutation"], "none")


if __name__ == "__main__":
    unittest.main()
