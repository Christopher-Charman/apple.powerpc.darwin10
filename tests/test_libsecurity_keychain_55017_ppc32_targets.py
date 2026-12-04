"""Source-only guard for the 10.6.8 keychain PPC32 target selection."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
REL = Path("libsecurity_keychain-55017/libsecurity_keychain.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / REL
WORKING = ROOT / "src/powerpc" / REL
PATCH = ROOT / "patches/libsecurity_keychain-55017-ppc32-targets.patch"
MANIFEST = ROOT / "patches/libsecurity_keychain-55017-ppc32-targets.json"
TARGETS = {
    "security_keychain": (
        "C27AD3780987FCDE001272E0", "C27AD3790987FCDE001272E0",
        "C27AD37A0987FCDE001272E0", "C27AD37B0987FCDE001272E0",
    ),
    "libsecurity_keychain": (
        "C27AD37D0987FCDE001272E0", "C27AD37E0987FCDE001272E0",
        "C27AD37F0987FCDE001272E0", "C27AD3800987FCDE001272E0",
    ),
}
ARCH_SETTINGS = "\t\t\t\tARCHS = ppc;\n\t\t\t\tVALID_ARCHS = ppc;\n"


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def select_ppc32(source):
    for ident in sum(TARGETS.values(), ()):
        pattern = re.compile(
            r"(^\t\t" + ident
            + r" /\* (?:Development|Deployment|normal with debug|Default) \*/ = \{\n"
            + r"\t\t\tisa = XCBuildConfiguration;\n"
            + r"\t\t\tbuildSettings = \{\n)", re.M
        )
        source, count = pattern.subn(lambda match: match.group(1) + ARCH_SETTINGS, source)
        if count != 1:
            raise AssertionError(f"expected one native target configuration {ident}, got {count}")
    return source


class KeychainPPC32SourceTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(blob_sha(UPSTREAM.read_bytes()),
                         "064b406814a6094702cf052fd83a7fa5a99340d7")
        self.assertEqual(working, select_ppc32(upstream))
        expected = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True), working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(REL),
            tofile="b/src/powerpc/" + str(REL),
        ))
        self.assertEqual(PATCH.read_text(), expected)

    def test_both_products_all_configurations(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertNotRegex(upstream, r"(?m)^\s*(?:ARCHS|VALID_ARCHS) =")
        for target, ids in TARGETS.items():
            self.assertIn(f'Build configuration list for PBXNativeTarget "{target}"', working)
            for ident in ids:
                start = re.search(r"(?m)^\t\t" + ident + r" /\*", working)
                self.assertIsNotNone(start)
                block = working[start.start():working.index("\t\t};", start.start())]
                self.assertEqual(block.count(ARCH_SETTINGS), 1)
        self.assertEqual(len(re.findall(r"(?m)^\s*ARCHS = ppc;$", working)), 8)
        self.assertEqual(len(re.findall(r"(?m)^\s*VALID_ARCHS = ppc;$", working)), 8)
        self.assertIn('productType = "com.apple.product-type.framework";', working)
        self.assertIn('productType = "com.apple.product-type.library.static";', working)

    def test_provenance(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "a58df3f1b414901c75a9569b21c6b7b15ae221bc")
        self.assertEqual(manifest["upstream_commit"], "c35aaf8e98cc2b1e4478624f5c757c85cf777f69")
        self.assertEqual(manifest["predecessor_commit"], "ea90fc0ccb871204c31611c4e8f107beab2c5bea")
        self.assertEqual(manifest["predecessor_tree_sha"], "e22835a1f8d69d2c60ac0fb8e7f549ca50903d14")
        self.assertEqual(manifest["upstream_project_blob"], blob_sha(UPSTREAM.read_bytes()))
        self.assertEqual(manifest["patch"], "patches/libsecurity_keychain-55017-ppc32-targets.patch")


if __name__ == "__main__":
    unittest.main()
