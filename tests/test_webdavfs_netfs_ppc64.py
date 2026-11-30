"""Source-only guard for webdavfs-293.2 NetFS PPC64 restoration."""

import difflib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = "webdavfs-293.2"
RELATIVE = Path(COMPONENT + "/webdavfs.xcodeproj/project.pbxproj")
PRISTINE = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/webdavfs-293.2-netfs-ppc64.patch"
MANIFEST = ROOT / "patches/webdavfs-293.2-netfs-ppc64.json"
PLUGIN_SOURCE = ROOT / "src/powerpc" / COMPONENT / "WebDAVPlugin/WebDAV_Mount.c"
LIB_SOURCE = ROOT / "src/powerpc" / COMPONENT / "webdavlib/webdavlib.c"

CONFIGS = (
    "5CDFF47A0E929DA900745F9B",
    "5CDFF47B0E929DA900745F9B",
    "8FBFB53D0F868C3B000B3B9B",
    "8FBFB53E0F868C3B000B3B9B",
)
OLD = 'ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc";'
NEW = 'ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc ppc64";'


def config_block(text: str, config_id: str) -> str:
    marker = "\t\t" + config_id + " "
    start = text.find(marker)
    if start < 0:
        raise AssertionError("missing configuration " + config_id)
    end = text.find("\n\t\t};", start)
    if end < 0:
        raise AssertionError("missing configuration end " + config_id)
    return text[start:end + len("\n\t\t};")]


class WebDAVNetFSPPC64Tests(unittest.TestCase):
    def test_exact_pristine_delta_and_patch(self):
        pristine = PRISTINE.read_text()
        working = WORKING.read_text()

        self.assertEqual(pristine.count(OLD), 4)
        self.assertEqual(working, pristine.replace(OLD, NEW))

        expected_patch = "".join(difflib.unified_diff(
            pristine.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "08f072506c887565f1124dab9854c5a786ee74b6")
        self.assertEqual(manifest["upstream_commit"], "9ec2900bb2eac0407910716a1c6f5da6ca56aaa1")

    def test_scope_and_dependency_contract(self):
        text = WORKING.read_text()
        for config_id in CONFIGS:
            self.assertIn(NEW, config_block(text, config_id))

        for config_id in CONFIGS[:2]:
            self.assertIn(
                'VALID_ARCHS = "ppc64 i386 ppc x86_64";',
                config_block(text, config_id),
            )

        self.assertIn(
            '5CDFF47C0E929DA900745F9B /* Build configuration list for PBXNativeTarget "WebDAVPlugin" */',
            text,
        )
        self.assertIn(
            '8FBFB53F0F868C59000B3B9B /* Build configuration list for PBXNativeTarget "webdavlib" */',
            text,
        )
        self.assertIn(
            'target = 8FBFB53B0F868C36000B3B9B /* webdavlib */;',
            text,
        )

    def test_affected_sources_are_architecture_generic(self):
        for source in (PLUGIN_SOURCE.read_text(), LIB_SOURCE.read_text()):
            for token in ("__ppc__", "__ppc64__", "__i386__", "__x86_64__"):
                self.assertNotIn(token, source)

        plugin = PLUGIN_SOURCE.read_text()
        library = LIB_SOURCE.read_text()
        self.assertIn("size_t", plugin)
        self.assertIn("CFIndex", plugin)
        self.assertIn("CFIndex", library)


if __name__ == "__main__":
    unittest.main()
