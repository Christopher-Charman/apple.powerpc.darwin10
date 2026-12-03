"""Source-only guard for libsecurity_asn1-36064 PPC32 targets."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("libsecurity_asn1-36064/libsecurity_asn1.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
HEADER_RELATIVE = Path("libsecurity_asn1-36064/lib/prcpucfg.h")
PATCH = ROOT / "patches/libsecurity_asn1-36064-ppc32-targets.patch"
MANIFEST = ROOT / "patches/libsecurity_asn1-36064-ppc32-targets.json"
CONFIG_IDS = (
    "C23B0CE509A298C500B7FCED", "C23B0CE609A298C500B7FCED",
    "C23B0CE709A298C500B7FCED", "C23B0CE909A298C500B7FCED",
    "C23B0CEA09A298C500B7FCED", "C23B0CEB09A298C500B7FCED",
)
ARCH_SETTINGS = "\t\t\t\tARCHS = ppc;\n\t\t\t\tVALID_ARCHS = ppc;\n"


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def add_ppc32_settings(source):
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


class ASN1PPC32SourceTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(blob_sha(UPSTREAM.read_bytes()),
                         "6f63ec0070ac661877797fc19fbbed2d724a34d2")
        self.assertEqual(working, add_ppc32_settings(upstream))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"],
                         "44965932028c948b4c147af2e5fc53ba045597d8")
        self.assertEqual(manifest["upstream_commit"],
                         "08e7ece51545ab82d0ac39271fba3877565ca548")
        self.assertEqual(manifest["predecessor_commit"],
                         "cdaf95b80c55e59f6af48286d60c7f2c31ec66d9")

    def test_both_targets_select_only_32_bit_ppc(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertNotIn("ARCHS = ppc;", upstream)
        self.assertEqual(working.count(ARCH_SETTINGS.splitlines(keepends=True)[0]), 6)
        self.assertEqual(working.count(ARCH_SETTINGS.splitlines(keepends=True)[1]), 6)
        self.assertNotIn("ppc64", working)
        for ident in CONFIG_IDS:
            self.assertIn(ident, working)
        base_header = (ROOT / "src/releases/10.6.8" / HEADER_RELATIVE).read_bytes()
        active_header = (ROOT / "src/powerpc" / HEADER_RELATIVE).read_bytes()
        self.assertEqual(base_header, active_header)
        self.assertIn(b"#define IS_BIG_ENDIAN 1", active_header)
        self.assertIn(b"#define PR_BYTES_PER_LONG   4L", active_header)
        self.assertIn(b"#define PR_ALIGN_OF_POINTER 4L", active_header)


if __name__ == "__main__":
    unittest.main()
