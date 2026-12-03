"""Source-only guard for the 36327 CDSA plug-in PPC32 targets."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("libsecurity_cdsa_plugin-36327/libsecurity_cdsa_plugin.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/libsecurity_cdsa_plugin-36327-ppc32-targets.patch"
MANIFEST = ROOT / "patches/libsecurity_cdsa_plugin-36327-ppc32-targets.json"
CONFIG_IDS = (
    "C27AD2E10987FCDD001272E0", "C27AD2E20987FCDD001272E0",
    "C27AD2E30987FCDD001272E0", "C27AD2E50987FCDD001272E0",
    "C27AD2E60987FCDD001272E0", "C27AD2E70987FCDD001272E0",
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
            raise AssertionError(f"expected one target configuration {ident}, got {count}")
    return source


class CDSAPluginPPC32SourceTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(blob_sha(UPSTREAM.read_bytes()),
                         "6a7297e3d3d0fa70ac2763900480baea63cd8703")
        self.assertEqual(working, select_ppc32(upstream))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

    def test_framework_and_library_select_ppc32_in_every_configuration(self):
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
        self.assertIn("productType = \"com.apple.product-type.framework\";", working)
        self.assertIn("productType = \"com.apple.product-type.library.static\";", working)

    def test_provenance_pins(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"],
                         "5e48b3e76caaef66743f77a8e50ef54a22fac723")
        self.assertEqual(manifest["upstream_commit"],
                         "466acd7d3d7e500e178c5e99ad9358e3d1a3e06a")
        self.assertEqual(manifest["predecessor_commit"],
                         "6b8dab4d6eba78dd0fba65b31f8d9db657f14381")
        self.assertEqual(manifest["upstream_project_blob"],
                         blob_sha(UPSTREAM.read_bytes()))


if __name__ == "__main__":
    unittest.main()
