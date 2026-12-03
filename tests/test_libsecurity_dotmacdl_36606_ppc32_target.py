"""Source-only regression for the Snow Leopard dotmacdl PPC32 bundle target."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
NAME = "libsecurity_dotmacdl-36606"
RELATIVE = Path(NAME) / "libsecurity_dotmacdl.xcodeproj/project.pbxproj"
RELEASE = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/libsecurity_dotmacdl-36606-ppc32-target.patch"
MANIFEST = ROOT / "patches/libsecurity_dotmacdl-36606-ppc32-target.json"
CONFIG_IDS = (
    "C27AD34F0987FCDE001272E0",
    "C27AD3500987FCDE001272E0",
    "C27AD3510987FCDE001272E0",
)
SETTINGS = "\t\t\t\tARCHS = ppc;\n\t\t\t\tVALID_ARCHS = ppc;\n"


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def select_ppc32(source):
    for ident in CONFIG_IDS:
        pattern = re.compile(
            r"(^\t\t" + ident + r" /\* (?:Development|Deployment|Default) \*/ = \{\n"
            r"\t\t\tisa = XCBuildConfiguration;\n"
            r"\t\t\tbuildSettings = \{\n)", re.M)
        source, count = pattern.subn(lambda match: match.group(1) + SETTINGS, source)
        if count != 1:
            raise AssertionError("expected one native configuration " + ident)
    return source


class DotMacDLPPC32SourceTests(unittest.TestCase):
    def test_exact_project_delta_and_patch(self):
        upstream = RELEASE.read_text()
        working = WORKING.read_text()
        self.assertEqual(blob_sha(RELEASE.read_bytes()),
                         "82169bfc2b66ad6f36981b7a870c8e85bb71c791")
        self.assertEqual(working, select_ppc32(upstream))
        expected = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE)))
        self.assertEqual(PATCH.read_text(), expected)

    def test_bundle_and_pristine_implementation(self):
        upstream = RELEASE.read_text()
        working = WORKING.read_text()
        self.assertNotRegex(upstream, r"(?m)^\s*(?:ARCHS|VALID_ARCHS) =")
        for ident in CONFIG_IDS:
            start = re.search(r"(?m)^\t\t" + ident + r" /\*", working)
            self.assertIsNotNone(start)
            block = working[start.start():working.index("\t\t};", start.start())]
            self.assertIn(SETTINGS, block)
        self.assertEqual(len(re.findall(r"(?m)^\s*ARCHS = ppc;$", working)), 3)
        self.assertEqual(len(re.findall(r"(?m)^\s*VALID_ARCHS = ppc;$", working)), 3)
        self.assertIn('productType = "com.apple.product-type.bundle";', working)
        release_root = RELEASE.parents[1]
        working_root = WORKING.parents[1]
        release_files = {p.relative_to(release_root) for p in release_root.rglob("*") if p.is_file()}
        working_files = {p.relative_to(working_root) for p in working_root.rglob("*") if p.is_file()}
        self.assertEqual(release_files, working_files)
        for path in release_files - {Path("libsecurity_dotmacdl.xcodeproj/project.pbxproj")}:
            self.assertEqual((release_root / path).read_bytes(), (working_root / path).read_bytes(), str(path))

    def test_provenance_pins(self):
        data = json.loads(MANIFEST.read_text())
        self.assertEqual(data["source_tree_sha"], "d1948ed2bb9014b42e62ee9e81deadd31fae4827")
        self.assertEqual(data["upstream_commit"], "770f604b70ba3e6f06dc894f4e469a76e98dcfff")
        self.assertEqual(data["predecessor_commit"], "b5475d5da2c3235788d04443c4b347ef52052daf")
        self.assertEqual(data["upstream_project_blob"], blob_sha(RELEASE.read_bytes()))
        self.assertEqual(data["patch"], str(PATCH.relative_to(ROOT)))


if __name__ == "__main__":
    unittest.main()
