"""Source-only regression guard for FileVault 36064 PPC32 targets."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
COMPONENT = Path("libsecurity_filevault-36064")
RELATIVE = COMPONENT / "libsecurity_filevault.xcodeproj/project.pbxproj"
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/libsecurity_filevault-36064-ppc32-targets.patch"
MANIFEST = ROOT / "patches/libsecurity_filevault-36064-ppc32-targets.json"
CONFIG_IDS = (
    "C27AD3670987FCDE001272E0", "C27AD3680987FCDE001272E0",
    "C27AD3690987FCDE001272E0", "C27AD36A0987FCDE001272E0",
    "C27AD36C0987FCDE001272E0", "C27AD36D0987FCDE001272E0",
    "C27AD36E0987FCDE001272E0", "C27AD36F0987FCDE001272E0",
)
ARCH_SETTINGS = "\t\t\t\tARCHS = ppc;\n\t\t\t\tVALID_ARCHS = ppc;\n"
SOURCE_NAMES = (
    "ExecCLITool.cpp", "ExecCLITool.h", "FVDIHLInterface.cpp",
    "FVDIHLInterface.h", "FileVault.cpp", "FileVaultPriv.h",
    "SFFileVault.cpp", "SFFileVault.h", "SecFileVaultCert.cpp",
    "SecFileVaultCert.h", "security_filevault.exp", "srCdsaUtils.cpp",
    "srCdsaUtils.h",
)


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def select_ppc32(source):
    for ident in CONFIG_IDS:
        pattern = re.compile(
            r"(^\t\t" + ident + r" /\* [^\n]+ = \{\n"
            r"\t\t\tisa = XCBuildConfiguration;\n"
            r"\t\t\tbuildSettings = \{\n)", re.M)
        source, count = pattern.subn(lambda match: match.group(1) + ARCH_SETTINGS, source)
        if count != 1:
            raise AssertionError("expected one configuration " + ident)
    return source


class FileVaultPPC32SourceTests(unittest.TestCase):
    def test_exact_project_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(blob_sha(UPSTREAM.read_bytes()),
                         "c4ec5f704e1a8aa7dda08fa71aef54d690512342")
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
                         "028993b88f9de13293469fb06f621dd99cd616d4")
        self.assertEqual(manifest["upstream_commit"],
                         "3be4d67d84417308dd9dba993b9941f95e71eed9")
        self.assertEqual(manifest["predecessor_commit"],
                         "5b62dc582988014626f5e53cb0ff305bc3cec57c")

    def test_both_targets_select_only_ppc32(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertNotIn("\t\t\t\tARCHS =", upstream)
        self.assertNotIn("\t\t\t\tVALID_ARCHS =", upstream)
        self.assertEqual(working.count("\t\t\t\tARCHS = ppc;\n"), 8)
        self.assertEqual(working.count("\t\t\t\tVALID_ARCHS = ppc;\n"), 8)
        self.assertNotIn("ppc64", working)
        for ident in CONFIG_IDS:
            self.assertIn(ident, working)

    def test_filevault_implementation_remains_official(self):
        for name in SOURCE_NAMES:
            relative = COMPONENT / "lib" / name
            release = (ROOT / "src/releases/10.6.8" / relative).read_bytes()
            working = (ROOT / "src/powerpc" / relative).read_bytes()
            self.assertEqual(working, release, name)
        main = (ROOT / "src/releases/10.6.8" / COMPONENT / "lib/SFFileVault.cpp").read_bytes()
        self.assertEqual(blob_sha(main), "c95f5174ab5ce48a6c7b138db38dbc407a380b05")


if __name__ == "__main__":
    unittest.main()
