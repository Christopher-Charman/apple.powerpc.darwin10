"""Source-only guard for libsecurity_cssm-40418 PPC32 native targets."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("libsecurity_cssm-40418/libsecurity_cssm.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/libsecurity_cssm-40418-ppc32-targets.patch"
MANIFEST = ROOT / "patches/libsecurity_cssm-40418-ppc32-targets.json"
CONFIG_IDS = (
    "C27AD3410987FCDE001272E0", "C27AD3420987FCDE001272E0",
    "C27AD3430987FCDE001272E0", "C27AD3450987FCDE001272E0",
    "C27AD3460987FCDE001272E0", "C27AD3470987FCDE001272E0",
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
            raise AssertionError(f"expected one native target configuration {ident}, got {count}")
    return source


class CSSMPPC32SourceTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(blob_sha(UPSTREAM.read_bytes()),
                         "a90987f6b4c8755ffe3b484137526049c6b66b84")
        self.assertEqual(working, select_ppc32(upstream))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

    def test_framework_and_library_select_ppc32(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertNotRegex(upstream, r"(?m)^\s*(?:ARCHS|VALID_ARCHS) =")
        for ident in CONFIG_IDS:
            start = re.search(r"(?m)^\t\t" + ident + r" /\*", working)
            self.assertIsNotNone(start)
            block = working[start.start():working.index("\t\t};", start.start())]
            self.assertIn(ARCH_SETTINGS, block)
        self.assertEqual(len(re.findall(r"(?m)^\s*ARCHS = ppc;$", working)), 6)
        self.assertEqual(len(re.findall(r"(?m)^\s*VALID_ARCHS = ppc;$", working)), 6)
        self.assertNotIn("ppc64", working)
        self.assertIn('productType = "com.apple.product-type.framework";', working)
        self.assertIn('productType = "com.apple.product-type.library.static";', working)

    def test_provenance_pins(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"],
                         "f91e7e4c293d1639899da8d8a2d540730f4434cb")
        self.assertEqual(manifest["upstream_commit"],
                         "e6d113cf46212894ad2d6bebb1100912abbb028b")
        self.assertEqual(manifest["predecessor_commit"],
                         "5429ffaf7854cbc515ad5aeef25540f6c0a036c2")
        self.assertEqual(manifest["upstream_project_blob"],
                         blob_sha(UPSTREAM.read_bytes()))


if __name__ == "__main__":
    unittest.main()
