"""Contract for exact Snow Leopard Libcompat dependency materialization."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/Libcompat-14.1"
MANIFEST = ROOT / "patches/Libcompat-14.1-snow-source.json"

TREE = "51219711ca96ada022b6290d49dfb9d6241dc271"
COMMIT = "edf2a13c125608950e3cdf6ab2ea5d03cdb8b981"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


class LibcompatSnowSourceTests(unittest.TestCase):
    def test_active_tree_is_exact_upstream_tree(self):
        self.assertEqual(git_object("src/powerpc/Libcompat-14.1"), TREE)

    def test_snow_leopard_superproject_pins_exact_upstream_commit(self):
        self.assertEqual(
            git_object("src/apple-darwin-10.6.8/Libcompat"),
            COMMIT,
        )

    def test_project_uses_apple_project_builder_architecture_layer(self):
        top = (ACTIVE / "Makefile").read_text(encoding="latin-1")
        self.assertIn("PROJECT_TYPE = Library", top)
        self.assertIn("MAKEFILEDIR = $(MAKEFILEPATH)/pb_makefiles", top)
        self.assertIn("MAKEFILE = library.make", top)
        for path in ("4.3.subproj/Makefile", "4.4.subproj/Makefile", "regexp.subproj/Makefile"):
            text = (ACTIVE / path).read_text(encoding="latin-1")
            self.assertIn("MAKEFILEDIR = $(MAKEFILEPATH)/pb_makefiles", text)
            self.assertIn("MAKEFILE = subproj.make", text)

    def test_source_has_no_architecture_specific_preprocessor_paths(self):
        forbidden = (
            "__i386__", "__x86_64__", "__ppc__", "__ppc64__",
            "__BIG_ENDIAN__", "__LITTLE_ENDIAN__",
        )
        for path in ACTIVE.rglob("*.c"):
            text = path.read_text(encoding="latin-1")
            for token in forbidden:
                self.assertNotIn(token, text, str(path))

    def test_manifest_pins_identity_and_no_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["snow_leopard_gitlink_commit"], COMMIT)
        self.assertFalse(manifest["release_manifest_member"])
        self.assertEqual(manifest["mutation"], "none")


if __name__ == "__main__":
    unittest.main()
