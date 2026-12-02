"""Source-only guard for the bzip2-21.1 PPC32 Xcode project correction."""

import difflib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
REL = Path("bzip2-21.1/bzip2.xcodeproj/project.pbxproj")
SNAPSHOT = ROOT / "src/releases/10.6.8" / REL
WORKING = ROOT / "src/powerpc" / REL
PATCH = ROOT / "patches/bzip2-21.1-ppc32-arch.patch"
MANIFEST = ROOT / "patches/bzip2-21.1-ppc32-arch.json"
OLD = "\t\t\t\tALWAYS_SEARCH_USER_PATHS = NO;"
NEW = OLD + "\n\t\t\t\tARCHS = ppc;\n\t\t\t\tVALID_ARCHS = ppc;"
PROJECT_CONFIG = "FD9B87C8104C7D8B0096D791"
NATIVE_CONFIGS = (
    "FD9B87DB104C7E630096D791",  # libbz2.dylib
    "FD9B87E2104C7E840096D791",  # libbz2.a
    "FD9B87EB104C7EAE0096D791",  # bzip2
    "FD9B87FD104C7ECC0096D791",  # bzip2recover
)


def configuration(project, identifier):
    pattern = rf"\b{identifier} /\* Release \*/ = \{{(.*?)\n\t\t\}};"
    found = re.findall(pattern, project, re.DOTALL)
    if len(found) != 1:
        raise AssertionError(f"expected one Release configuration {identifier}")
    return found[0]


class Bzip2PPC32SourceTests(unittest.TestCase):
    def test_exact_patch_from_immutable_snapshot(self):
        snapshot = SNAPSHOT.read_text()
        working = WORKING.read_text()
        self.assertEqual(snapshot.count(OLD), 1)
        self.assertEqual(working, snapshot.replace(OLD, NEW, 1))
        expected = "".join(difflib.unified_diff(
            snapshot.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(REL),
            tofile="b/src/powerpc/" + str(REL),
        ))
        self.assertEqual(PATCH.read_text(), expected)
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"],
                         "7b2c76c69513b83eb8eb23b3843d5fc1a92881ef")
        self.assertEqual(manifest["upstream_commit"],
                         "a015929f76dd0d2135fd52a86b186ac7c32d4d0f")
        self.assertEqual(manifest["changed_paths"],
                         ["src/powerpc/" + str(REL)])

    def test_all_four_native_products_inherit_ppc32(self):
        project = WORKING.read_text()
        release = configuration(project, PROJECT_CONFIG)
        self.assertIn("ARCHS = ppc;", release)
        self.assertIn("VALID_ARCHS = ppc;", release)
        self.assertEqual([line.strip() for line in project.splitlines()].count(
            "ARCHS = ppc;"), 1)
        self.assertEqual([line.strip() for line in project.splitlines()].count(
            "VALID_ARCHS = ppc;"), 1)
        for identifier in NATIVE_CONFIGS:
            target = configuration(project, identifier)
            self.assertNotIn("ARCHS =", target)
            self.assertNotIn("VALID_ARCHS =", target)

    def test_21_1_decompressor_guard_is_preserved(self):
        path = Path("bzip2-21.1/bzip2/decompress.c")
        snapshot = (ROOT / "src/releases/10.6.8" / path).read_bytes()
        working = (ROOT / "src/powerpc" / path).read_bytes()
        self.assertEqual(working, snapshot)
        self.assertIn(b"if (N >= 2*1024*1024) RETURN(BZ_DATA_ERROR);",
                      working)


if __name__ == "__main__":
    unittest.main()
