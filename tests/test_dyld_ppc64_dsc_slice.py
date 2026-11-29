"""Source-only guard for dyld-132.13 PPC64 dsc static-library slice."""

import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
BASE = ROOT / "src/powerpc/dyld-132.13"
PRISTINE = ROOT / "src/releases/10.6.8/dyld-132.13"
PROJECT = BASE / "dyld.xcodeproj/project.pbxproj"
PATCH = ROOT / "patches/dyld-132.13-ppc64-dsc-slice.patch"
MANIFEST = ROOT / "patches/dyld-132.13-ppc64-dsc-slice.json"

DEBUG_ID = "F9F2A55A0F7AEE9900B7C9EB"
RELEASE_ID = "F9F2A55B0F7AEE9900B7C9EB"


def config_block(text, config_id):
    return text.split(config_id, 1)[1].split("\t\t};", 1)[0]


class DyldPPC64DSCSliceTests(unittest.TestCase):
    def test_dsc_debug_and_release_build_powerpc_slices(self):
        project = PROJECT.read_text()
        pristine = (PRISTINE / "dyld.xcodeproj/project.pbxproj").read_text()

        for config_id in (DEBUG_ID, RELEASE_ID):
            block = config_block(project, config_id)
            self.assertIn('ARCHS = "ppc ppc64";', block)
            self.assertNotIn("i386", block)
            self.assertNotIn("x86_64", block)
            self.assertIn("PRODUCT_NAME = dsc;", block)

        self.assertNotIn("ARCHS =", config_block(pristine, DEBUG_ID))
        self.assertIn(
            'ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";',
            config_block(pristine, RELEASE_ID),
        )

    def test_cache_tool_dependency_and_parser_are_already_present(self):
        project = PROJECT.read_text()
        source = (BASE / "launch-cache/dsc_iterator.cpp").read_text()
        archs = (BASE / "launch-cache/Architectures.hpp").read_text()

        self.assertIn(
            "target = F9F2A5580F7AEE9800B7C9EB /* dsc */;",
            project,
        )
        self.assertIn(
            "productReference = F9F2A5590F7AEE9800B7C9EB /* libdsc.a */;",
            project,
        )
        self.assertIn('"dyld_v1   ppc64"', source)
        self.assertIn("walkImages<ppc64>(cache, callback)", source)
        self.assertIn("struct ppc64", archs)
        ppc64 = archs.split("struct ppc64", 1)[1].split("};", 1)[0]
        self.assertIn("Pointer64<BigEndian>", ppc64)

    def test_patch_is_target_wiring_only(self):
        patch = PATCH.read_text()
        self.assertEqual(patch.count("--- a/"), 1)
        self.assertEqual(patch.count("+++ b/"), 1)
        self.assertIn(
            "src/powerpc/dyld-132.13/dyld.xcodeproj/project.pbxproj",
            patch,
        )
        self.assertEqual(patch.count('+\t\t\t\tARCHS = "ppc ppc64";'), 2)
        self.assertNotIn("dsc_iterator.cpp", patch)
        self.assertNotIn("walkImages<ppc64>", patch)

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
