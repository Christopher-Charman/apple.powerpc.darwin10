"""Source-only guard for libsecurity_manifest-36064 PPC32 target selection."""

import difflib
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_ROOT = "src/powerpc/libsecurity_manifest-36064"
RELEASE_ROOT = "src/releases/10.6.8/libsecurity_manifest-36064"
PROJECT = "libsecurity_manifest.xcodeproj/project.pbxproj"
ACTIVE = ROOT / ACTIVE_ROOT / PROJECT
RELEASE = ROOT / RELEASE_ROOT / PROJECT
PATCH = ROOT / "patches/libsecurity_manifest-36064-ppc32-targets.patch"
MANIFEST = ROOT / "patches/libsecurity_manifest-36064-ppc32-targets.json"
RELEASE_TREE = "cc27d6c356eac0964d0a4e7a0c61e07e318c2941"
RELEASE_PROJECT_BLOB = "1d052c96b8ec8352bdb4e1cfe0b21660cfd9edbd"
ACTIVE_TREE = "d637efe3b423114071becbec57a0738b5d00994b"

NATIVE_CONFIGS = (
    ("C27AD3930987FCDE001272E0", "Development"),
    ("C27AD3940987FCDE001272E0", "Deployment"),
    ("C27AD3950987FCDE001272E0", "Default"),
    ("C27AD3970987FCDE001272E0", "Development"),
    ("C27AD3980987FCDE001272E0", "Deployment"),
    ("C27AD3990987FCDE001272E0", "Default"),
)
PROJECT_CONFIGS = (
    ("C27AD39B0987FCDE001272E0", "Development"),
    ("C27AD39C0987FCDE001272E0", "Deployment"),
    ("C27AD39D0987FCDE001272E0", "Default"),
)


def git_output(*args):
    return subprocess.check_output(["git"] + list(args), cwd=str(ROOT), universal_newlines=True).strip()


def block(source, ident, name):
    marker = "\t\t" + ident + " /* " + name + " */ = {"
    start = source.index(marker)
    end = source.index("\n\t\t};", start)
    return source[start:end]


def tree_entries(treeish):
    entries = {}
    for line in git_output("ls-tree", "-r", treeish).splitlines():
        meta, path = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            entries[path] = (mode, sha)
    return entries


class SecurityManifestPPC32Tests(unittest.TestCase):
    def test_release_identity_manifest_and_active_tree(self):
        self.assertEqual(git_output("rev-parse", "HEAD:" + RELEASE_ROOT), RELEASE_TREE)
        self.assertEqual(git_output("rev-parse", "HEAD:" + RELEASE_ROOT + "/" + PROJECT), RELEASE_PROJECT_BLOB)
        self.assertEqual(git_output("rev-parse", "HEAD:" + ACTIVE_ROOT), ACTIVE_TREE)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["release_tree_sha"], RELEASE_TREE)
        self.assertEqual(manifest["release_project_blob_sha"], RELEASE_PROJECT_BLOB)
        self.assertEqual(manifest["active_tree_sha"], ACTIVE_TREE)

    def test_exact_twelve_line_project_delta(self):
        release = RELEASE.read_text(encoding="latin-1")
        active = ACTIVE.read_text(encoding="latin-1")
        expected = release
        for ident, name in NATIVE_CONFIGS:
            original = block(expected, ident, name)
            self.assertNotIn("ARCHS =", original)
            self.assertNotIn("VALID_ARCHS =", original)
            changed = original.replace(
                "\t\t\tbuildSettings = {\n",
                "\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",
                1,
            )
            changed = changed.replace(
                "\t\t\t\tPRODUCT_NAME = security_manifest;",
                "\t\t\t\tPRODUCT_NAME = security_manifest;\n\t\t\t\tVALID_ARCHS = ppc;",
                1,
            )
            expected = expected.replace(original, changed, 1)
        self.assertEqual(active, expected)
        expected_patch = "".join(difflib.unified_diff(
            release.splitlines(keepends=True),
            active.splitlines(keepends=True),
            fromfile="a/" + ACTIVE_ROOT + "/" + PROJECT,
            tofile="b/" + ACTIVE_ROOT + "/" + PROJECT,
        ))
        self.assertEqual(PATCH.read_text(encoding="utf-8"), expected_patch)
        added = [line for line in expected_patch.splitlines() if line.startswith("+") and not line.startswith("+++") ]
        removed = [line for line in expected_patch.splitlines() if line.startswith("-") and not line.startswith("---") ]
        self.assertEqual(len(added), 12)
        self.assertEqual(removed, [])

    def test_all_native_configs_select_ppc32(self):
        project = ACTIVE.read_text(encoding="latin-1")
        for ident, name in NATIVE_CONFIGS:
            cfg = block(project, ident, name)
            self.assertEqual(cfg.splitlines().count("\t\t\t\tARCHS = ppc;"), 1)
            self.assertEqual(cfg.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"), 1)
            self.assertIn("PRODUCT_NAME = security_manifest;", cfg)

    def test_project_configs_remain_architecture_neutral(self):
        project = ACTIVE.read_text(encoding="latin-1")
        for ident, name in PROJECT_CONFIGS:
            cfg = block(project, ident, name)
            self.assertNotIn("ARCHS =", cfg)
            self.assertNotIn("VALID_ARCHS =", cfg)

    def test_only_project_blob_differs_from_release(self):
        active = tree_entries("HEAD:" + ACTIVE_ROOT)
        release = tree_entries("HEAD:" + RELEASE_ROOT)
        self.assertEqual(set(active), set(release))
        changed = {path for path in active if active[path] != release[path]}
        self.assertEqual(changed, {PROJECT})
        for path in active:
            if path.endswith((".c", ".cc", ".cpp", ".h", ".m", ".mm", ".s", ".S")):
                self.assertEqual(active[path], release[path], path)


if __name__ == "__main__":
    unittest.main()
