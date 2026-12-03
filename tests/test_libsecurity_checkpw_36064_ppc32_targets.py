"""Source-only regression guard for libsecurity_checkpw-36064 PPC32 targets."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
COMPONENT = Path("libsecurity_checkpw-36064")
RELATIVE = COMPONENT / "libsecurity_checkpw.xcodeproj/project.pbxproj"
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/libsecurity_checkpw-36064-ppc32-targets.patch"
MANIFEST = ROOT / "patches/libsecurity_checkpw-36064-ppc32-targets.json"
CONFIG_IDS = (
    "C27AD30F0987FCDE001272E0", "C27AD3100987FCDE001272E0",
    "C27AD3110987FCDE001272E0", "C27AD3130987FCDE001272E0",
    "C27AD3140987FCDE001272E0", "C27AD3150987FCDE001272E0",
)
ARCH_SETTINGS = "\t\t\t\tARCHS = ppc;\n\t\t\t\tVALID_ARCHS = ppc;\n"


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def select_ppc32(source):
    for ident in CONFIG_IDS:
        pattern = re.compile(
            r"(^\t\t" + ident +
            r" /\* (?:Development|Deployment|Default) \*/ = \{\n"
            r"\t\t\tisa = XCBuildConfiguration;\n"
            r"\t\t\tbuildSettings = \{\n)", re.M)
        source, count = pattern.subn(lambda match: match.group(1) + ARCH_SETTINGS, source)
        if count != 1:
            raise AssertionError(f"expected one configuration {ident}, got {count}")
    return source


class CheckpwPPC32SourceTests(unittest.TestCase):
    def test_exact_project_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(blob_sha(UPSTREAM.read_bytes()),
                         "bc2606b57e8ab844963055651d1a49549ab48b5f")
        self.assertEqual(working, select_ppc32(upstream))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"],
                         "d6484c119b2a751d480c1222e357aca2a092c063")
        self.assertEqual(manifest["upstream_commit"],
                         "f540b63e3c007dae7a46030cabe0d78e4e655798")
        self.assertEqual(manifest["predecessor_commit"],
                         "931e03123a077b1d3eedf553fd298feb82558ac1")

    def test_both_targets_select_only_ppc32(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertNotIn("\t\t\t\tARCHS =", upstream)
        self.assertNotIn("\t\t\t\tVALID_ARCHS =", upstream)
        self.assertEqual(working.count("\t\t\t\tARCHS = ppc;\n"), 6)
        self.assertEqual(working.count("\t\t\t\tVALID_ARCHS = ppc;\n"), 6)
        self.assertNotIn("ppc64", working)
        for ident in CONFIG_IDS:
            self.assertIn(ident, working)

    def test_authentication_source_remains_official(self):
        for name, expected in (
            ("checkpw.c", "320fa55e62c9a8b9f1f162a7530525140d50b8a1"),
            ("checkpw.h", "e5dc7a9deabece83ac151f1b186e5d36a276d5ca"),
        ):
            relative = COMPONENT / "lib" / name
            release = (ROOT / "src/releases/10.6.8" / relative).read_bytes()
            working = (ROOT / "src/powerpc" / relative).read_bytes()
            self.assertEqual(blob_sha(release), expected)
            self.assertEqual(working, release)


if __name__ == "__main__":
    unittest.main()
