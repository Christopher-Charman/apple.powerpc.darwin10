"""Source-only guard for the 38579 LDAP DL native PPC32 bundle target."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("libsecurity_ldap_dl-38579/libsecurity_ldap_dl.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/libsecurity_ldap_dl-38579-ppc32-target.patch"
MANIFEST = ROOT / "patches/libsecurity_ldap_dl-38579-ppc32-target.json"
TARGET_CONFIGS = (
    "C27AD3890987FCDE001272E0",
    "C27AD38A0987FCDE001272E0",
    "C27AD38B0987FCDE001272E0",
)
ARCH_SETTINGS = "\t\t\t\tARCHS = ppc;\n\t\t\t\tVALID_ARCHS = ppc;\n"


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def select_ppc32(source):
    for ident in TARGET_CONFIGS:
        pattern = re.compile(
            r"(^\t\t" + ident +
            r" /\* (?:Development|Deployment|Default) \*/ = \{\n"
            r"\t\t\tisa = XCBuildConfiguration;\n"
            r"\t\t\tbuildSettings = \{\n)", re.M)
        source, count = pattern.subn(lambda match: match.group(1) + ARCH_SETTINGS, source)
        if count != 1:
            raise AssertionError(f"expected one LDAP target configuration {ident}, got {count}")
    return source


class LDAPDLPPC32SourceTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(blob_sha(UPSTREAM.read_bytes()),
                         "f37fb393cfcfc34328cb250b4511a74727836237")
        self.assertEqual(working, select_ppc32(upstream))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

    def test_native_bundle_selects_ppc32_in_every_configuration(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        for ident in TARGET_CONFIGS:
            self.assertIn("\t\t" + ident + " /*", working)
            block = working.split("\t\t" + ident + " /*", 1)[1].split("\t\t};", 1)[0]
            self.assertIn(ARCH_SETTINGS, block)
        self.assertEqual(len(re.findall(r"(?m)^\s*ARCHS = ppc;$", working)), 3)
        self.assertEqual(len(re.findall(r"(?m)^\s*VALID_ARCHS = ppc;$", working)), 3)
        self.assertNotRegex(upstream, r"(?m)^\s*VALID_ARCHS =")
        self.assertIn('ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc";', working)
        self.assertEqual(working.count('productType = "com.apple.product-type.bundle";'), 1)
        self.assertNotIn("ppc64", working)

    def test_provenance_pins(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"],
                         "d405c75411d6f43a46564b8cf1ab89641e80d8d8")
        self.assertEqual(manifest["upstream_commit"],
                         "57ff8c93e6bf8d195fbd39fd9b8c613f512fd474")
        self.assertEqual(manifest["predecessor_commit"],
                         "f526b632a827b0a7570baf320a6a0723916163cd")
        self.assertEqual(manifest["predecessor_tree_sha"],
                         "5153471f93f7ea935130bfe1de4525ed4b946bf0")
        self.assertEqual(manifest["predecessor_project_blob"],
                         "b7cf30f83582d00289f941bc1ea41dd4ea55166f")
        self.assertEqual(manifest["upstream_project_blob"], blob_sha(UPSTREAM.read_bytes()))
        self.assertEqual(manifest["patch"], str(PATCH.relative_to(ROOT)))


if __name__ == "__main__":
    unittest.main()
