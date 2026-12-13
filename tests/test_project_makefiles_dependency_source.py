"""Contract for the exact Snow Leopard project_makefiles dependency source."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/project_makefiles-126"
MANIFEST = ROOT / "patches/project_makefiles-126-snow-source.json"

TREE = "f0471e012c1d479b5f648a1bee4a503678503889"
COMMIT = "bf8c5b10bcc935d0afc39cf20f5624ae5779c580"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


class ProjectMakefilesSnowSourceTests(unittest.TestCase):
    def test_active_tree_is_exact_upstream_tree(self):
        self.assertEqual(git_object("src/powerpc/project_makefiles-126"), TREE)

    def test_snow_leopard_superproject_pins_exact_upstream_commit(self):
        self.assertEqual(
            git_object("src/apple-darwin-10.6.8/project_makefiles"),
            COMMIT,
        )

    def test_architecture_selection_remains_generic_and_ppc_capable(self):
        common = (ACTIVE / "common.make").read_text(encoding="latin-1")
        self.assertIn('if [ -n "$(RC_ARCHS)" ] ; then', common)
        self.assertIn('if [ -n "$(TARGET_ARCHS)" ] ; then', common)
        self.assertIn('for included_arch in $(INCLUDED_ARCHS) none ; do', common)
        self.assertIn('for excluded_arch in $(EXCLUDED_ARCHS) none ; do', common)

        for name in ("app.make", "tool.make", "library.make", "bundle-common.make"):
            text = (ACTIVE / name).read_text(encoding="latin-1")
            self.assertIn('RC_CFLAGS = -arch $$arch', text)
            self.assertIn('RC_ARCHS = $$archs', text)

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
