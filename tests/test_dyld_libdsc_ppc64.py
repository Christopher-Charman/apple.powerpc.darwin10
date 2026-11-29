"""Source-only guard for dyld-132.13 PPC64 libdsc slice restoration."""

import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
BASE = ROOT / "src/powerpc/dyld-132.13"
PROJECT = BASE / "dyld.xcodeproj/project.pbxproj"
PRISTINE = ROOT / "src/releases/10.6.8/dyld-132.13/dyld.xcodeproj/project.pbxproj"
PATCH = ROOT / "patches/dyld-132.13-libdsc-ppc64.patch"
MANIFEST = ROOT / "patches/dyld-132.13-libdsc-ppc64.json"
ITERATOR = BASE / "launch-cache/dsc_iterator.cpp"

DSC_DEBUG = "F9F2A55A0F7AEE9900B7C9EB"
DSC_RELEASE = "F9F2A55B0F7AEE9900B7C9EB"


def config_block(text, config_id):
    return text.split(config_id, 1)[1].split("\t\t};", 1)[0]


class DyldLibdscPPC64Tests(unittest.TestCase):
    def test_dsc_debug_and_release_build_ppc32_and_ppc64(self):
        project = PROJECT.read_text()
        for config_id in (DSC_DEBUG, DSC_RELEASE):
            block = config_block(project, config_id)
            self.assertIn("ARCHS = (", block)
            self.assertIn("\t\t\t\t\tppc,", block)
            self.assertIn("\t\t\t\t\tppc64,", block)
            self.assertIn("PRODUCT_NAME = dsc;", block)

        pristine = PRISTINE.read_text()
        self.assertNotIn("ppc64", config_block(pristine, DSC_DEBUG))
        self.assertNotIn("ppc64", config_block(pristine, DSC_RELEASE))

    def test_cache_tool_explicitly_depends_on_libdsc(self):
        project = PROJECT.read_text()
        self.assertIn(
            "target = F9F2A5580F7AEE9800B7C9EB /* dsc */;",
            project,
        )
        self.assertIn(
            "productReference = F9F2A5590F7AEE9800B7C9EB /* libdsc.a */;",
            project,
        )

    def test_accepted_ppc64_iterator_dependency_is_preserved(self):
        iterator = ITERATOR.read_text()
        self.assertIn('"dyld_v1   ppc64"', iterator)
        self.assertIn("dyld::walkImages<ppc64>(cache, callback)", iterator)

    def test_patch_is_project_only(self):
        patch = PATCH.read_text()
        self.assertEqual(patch.count("--- a/"), 1)
        self.assertEqual(patch.count("+++ b/"), 1)
        self.assertIn(
            "src/powerpc/dyld-132.13/dyld.xcodeproj/project.pbxproj",
            patch,
        )
        self.assertNotIn("dsc_iterator.cpp", patch)
        self.assertEqual(patch.count("+\t\t\t\t\tppc64,"), 2)

    def test_provenance_is_pinned(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(
            manifest["source_tree_sha"],
            "24bbd98dada6742b194fbf0b9f236ce93e80ee69",
        )
        self.assertEqual(
            manifest["upstream_commit"],
            "aa1d7f7a6fb257f393648940bfc32c06fa886458",
        )
        self.assertEqual(
            manifest["powerpc_base_commit"],
            "ef2443348c910b2bf6498a5bcb5da384da1d2bab",
        )


if __name__ == "__main__":
    unittest.main()
