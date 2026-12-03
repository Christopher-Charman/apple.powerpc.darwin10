"""Static guard for libarchive-14 Snow Leopard PPC32 target policy."""

import difflib
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/libarchive-14/libarchive.xcodeproj/project.pbxproj"
RELEASE = ROOT / "src/releases/10.6.8/libarchive-14/libarchive.xcodeproj/project.pbxproj"
PATCH = ROOT / "patches/libarchive-14-ppc32-target.patch"
RELEASE_TREE = "8cfc3a973849531cd55cf551d110bc74bbde386b"
RELEASE_PROJECT_BLOB = "4a45cfd114d32dc0108cfdc45c9a5a83fe13a540"


def git_output(*args):
    return subprocess.check_output(["git"] + list(args), cwd=str(ROOT), universal_newlines=True).strip()


def block(source, marker):
    start = source.index(marker)
    end = source.index("\n\t\t};", start)
    return source[start:end]


class LibarchivePPC32TargetTests(unittest.TestCase):
    def test_release_identity_and_exact_delta(self):
        self.assertEqual(git_output("rev-parse", "HEAD:src/releases/10.6.8/libarchive-14"), RELEASE_TREE)
        self.assertEqual(git_output("rev-parse", "HEAD:src/releases/10.6.8/libarchive-14/libarchive.xcodeproj/project.pbxproj"), RELEASE_PROJECT_BLOB)
        release = RELEASE.read_text(encoding="latin-1")
        active = ACTIVE.read_text(encoding="latin-1")
        marker = "\t\tFD9B8950104D9EED0096D791 /* Release */ = {"
        old = block(release, marker)
        self.assertNotIn("ARCHS =", old)
        self.assertNotIn("VALID_ARCHS =", old)
        new = old.replace("\t\t\tbuildSettings = {\n", "\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n", 1)
        new = new.replace("\t\t\t\tUSE_HEADERMAP = NO;", "\t\t\t\tUSE_HEADERMAP = NO;\n\t\t\t\tVALID_ARCHS = ppc;", 1)
        expected = release.replace(old, new, 1)
        self.assertEqual(active, expected)
        expected_patch = "".join(difflib.unified_diff(
            release.splitlines(keepends=True), active.splitlines(keepends=True),
            fromfile="a/src/powerpc/libarchive-14/libarchive.xcodeproj/project.pbxproj",
            tofile="b/src/powerpc/libarchive-14/libarchive.xcodeproj/project.pbxproj"))
        self.assertEqual(PATCH.read_text(encoding="utf-8"), expected_patch)

    def test_runtime_targets_inherit_project_ppc_policy(self):
        project = ACTIVE.read_text(encoding="latin-1")
        common = block(project, "\t\tFD9B8950104D9EED0096D791 /* Release */ = {")
        self.assertEqual(common.splitlines().count("\t\t\t\tARCHS = ppc;"), 1)
        self.assertEqual(common.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"), 1)
        for ident, product in (
            ("FD9B8964104D9F060096D791", "archive.2"),
            ("FD9B8A21104DCB9B0096D791", "bsdtar"),
            ("FD9B8A55104DCC640096D791", "cpio"),
        ):
            target = block(project, "\t\t" + ident + " /* Release */ = {")
            self.assertIn("PRODUCT_NAME = " + product + ";", target)
            self.assertNotIn("ARCHS =", target)
            self.assertNotIn("VALID_ARCHS =", target)


if __name__ == "__main__":
    unittest.main()
