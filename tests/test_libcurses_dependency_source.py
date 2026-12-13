"""Contract for exact Snow Leopard Libcurses dependency materialization."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/Libcurses-24"
MANIFEST = ROOT / "patches/Libcurses-24-snow-source.json"

TREE = "113107c2b4288ae0c08544e1e735796c59df9732"
COMMIT = "fc65992abf54a403bd2cd5aa1a0b24531b214f02"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


class LibcursesSnowSourceTests(unittest.TestCase):
    def test_active_tree_is_exact_upstream_tree(self):
        self.assertEqual(git_object("src/powerpc/Libcurses-24"), TREE)

    def test_snow_leopard_superproject_pins_exact_upstream_commit(self):
        self.assertEqual(git_object("src/apple-darwin-10.6.8/Libcurses"), COMMIT)

    def test_project_uses_apple_project_builder_architecture_layer(self):
        text = (ACTIVE / "Makefile").read_text(encoding="latin-1")
        self.assertIn("PROJECT_TYPE = Library", text)
        self.assertIn("MAKEFILEDIR = $(MAKEFILEPATH)/pb_makefiles", text)
        self.assertIn("MAKEFILE = library.make", text)
        self.assertTrue((ROOT / "src/powerpc/pb_makefiles-1001/common.make").is_file())

    def test_source_has_no_explicit_cpu_endian_or_lp64_selector(self):
        forbidden = (
            "__i386__", "__x86_64__", "__ppc__", "__ppc64__", "__LP64__",
            "BYTE_ORDER", "BIG_ENDIAN", "LITTLE_ENDIAN",
        )
        for path in list(ACTIVE.glob("*.c")) + list(ACTIVE.glob("*.h")):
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
