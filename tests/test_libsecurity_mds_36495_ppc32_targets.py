"""Source-only guard for libsecurity_mds-36495 PPC32 target selection."""

import difflib
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_ROOT = "src/powerpc/libsecurity_mds-36495"
RELEASE_ROOT = "src/releases/10.6.8/libsecurity_mds-36495"
PROJECT = "libsecurity_mds.xcodeproj/project.pbxproj"
ACTIVE = ROOT / ACTIVE_ROOT / PROJECT
RELEASE = ROOT / RELEASE_ROOT / PROJECT
PATCH = ROOT / "patches/libsecurity_mds-36495-ppc32-targets.patch"
MANIFEST = ROOT / "patches/libsecurity_mds-36495-ppc32-targets.json"
RELEASE_TREE = "4e96c111b05578d5761db700df7e9aaf4ca3301a"
RELEASE_PROJECT_BLOB = "47713797e31ef2bbdd07d2da7e679080838c5b6c"
ACTIVE_TREE = "1c11139fa369a2b4521d416e7094af5267f601b5"

NATIVE_CONFIGS = (
    ("C27AD3A10987FCDE001272E0", "Development"),
    ("C27AD3A20987FCDE001272E0", "Deployment"),
    ("C27AD3A30987FCDE001272E0", "Default"),
    ("C27AD3A50987FCDE001272E0", "Development"),
    ("C27AD3A60987FCDE001272E0", "Deployment"),
    ("C27AD3A70987FCDE001272E0", "Default"),
)
PROJECT_CONFIGS = (
    ("C27AD3A90987FCDE001272E0", "Development"),
    ("C27AD3AA0987FCDE001272E0", "Deployment"),
    ("C27AD3AB0987FCDE001272E0", "Default"),
)

def git_output(*args):
    return subprocess.check_output(["git"] + list(args), cwd=str(ROOT), universal_newlines=True).strip()

def block(source, ident, name):
    marker = "\t\t" + ident + " /* " + name + " */ = {"
    start = source.index(marker)
    end = source.index("\n\t\t};", start)
    return source[start:end]

def tree_entries(treeish):
    result = {}
    for line in git_output("ls-tree", "-r", treeish).splitlines():
        meta, path = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[path] = (mode, sha)
    return result

class SecurityMDSPPC32Tests(unittest.TestCase):
    def test_release_identity_manifest_and_active_tree(self):
        self.assertEqual(git_output("rev-parse", "HEAD:" + RELEASE_ROOT), RELEASE_TREE)
        self.assertEqual(git_output("rev-parse", "HEAD:" + RELEASE_ROOT + "/" + PROJECT), RELEASE_PROJECT_BLOB)
        self.assertEqual(git_output("rev-parse", "HEAD:" + ACTIVE_ROOT), ACTIVE_TREE)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["release_tree_sha"], RELEASE_TREE)
        self.assertEqual(manifest["release_project_blob_sha"], RELEASE_PROJECT_BLOB)
        self.assertEqual(manifest["active_tree_sha"], ACTIVE_TREE)

    def test_exact_project_delta(self):
        release = RELEASE.read_text(encoding="latin-1")
        active = ACTIVE.read_text(encoding="latin-1")
        expected = release
        for ident, name in NATIVE_CONFIGS:
            original = block(expected, ident, name)
            self.assertNotIn("ARCHS =", original)
            self.assertNotIn("VALID_ARCHS =", original)
            changed = original.replace("\t\t\tbuildSettings = {\n", "\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n", 1)
            changed = changed.replace("\t\t\t\tPRODUCT_NAME = security_mds;", "\t\t\t\tPRODUCT_NAME = security_mds;\n\t\t\t\tVALID_ARCHS = ppc;", 1)
            expected = expected.replace(original, changed, 1)
        self.assertEqual(active, expected)
        expected_patch = "".join(difflib.unified_diff(
            release.splitlines(keepends=True), active.splitlines(keepends=True),
            fromfile="a/" + ACTIVE_ROOT + "/" + PROJECT,
            tofile="b/" + ACTIVE_ROOT + "/" + PROJECT,
        ))
        self.assertEqual(PATCH.read_text(encoding="utf-8"), expected_patch)

    def test_native_and_project_architecture_boundaries(self):
        project = ACTIVE.read_text(encoding="latin-1")
        for ident, name in NATIVE_CONFIGS:
            cfg = block(project, ident, name)
            self.assertEqual(cfg.splitlines().count("\t\t\t\tARCHS = ppc;"), 1)
            self.assertEqual(cfg.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"), 1)
            self.assertIn("PRODUCT_NAME = security_mds;", cfg)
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
