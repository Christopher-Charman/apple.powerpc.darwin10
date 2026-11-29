"""Source-only guard for dyld-132.13 PPC64 dsc helper closure."""

import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
BASE = ROOT / "src/powerpc/dyld-132.13"
PRISTINE = ROOT / "src/releases/10.6.8/dyld-132.13"
PATCH = ROOT / "patches/dyld-132.13-ppc64-dsc.patch"
MANIFEST = ROOT / "patches/dyld-132.13-ppc64-dsc.json"

DSC_DEBUG = "F9F2A55A0F7AEE9900B7C9EB"
DSC_RELEASE = "F9F2A55B0F7AEE9900B7C9EB"


def config_block(text, config_id):
    return text.split(config_id, 1)[1].split("\t\t};", 1)[0]


class DyldPPC64DSCTests(unittest.TestCase):
    def test_dsc_builds_ppc32_and_ppc64(self):
        project = (BASE / "dyld.xcodeproj/project.pbxproj").read_text()
        pristine = (PRISTINE / "dyld.xcodeproj/project.pbxproj").read_text()

        for config_id in (DSC_DEBUG, DSC_RELEASE):
            self.assertIn(
                'ARCHS = "ppc ppc64";',
                config_block(project, config_id),
            )

        self.assertNotIn(
            'ARCHS = "ppc ppc64";',
            config_block(pristine, DSC_DEBUG),
        )
        self.assertIn(
            'ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";',
            config_block(pristine, DSC_RELEASE),
        )

    def test_cache_tool_depends_on_dsc_target(self):
        project = (BASE / "dyld.xcodeproj/project.pbxproj").read_text()
        self.assertIn(
            "target = F9F2A5580F7AEE9800B7C9EB /* dsc */;",
            project,
        )
        self.assertIn(
            "productReference = F9F2A5590F7AEE9800B7C9EB /* libdsc.a */;",
            project,
        )

    def test_iterator_accepts_ppc64_cache(self):
        source = (BASE / "launch-cache/dsc_iterator.cpp").read_text()
        pristine = (PRISTINE / "launch-cache/dsc_iterator.cpp").read_text()
        architectures = (BASE / "launch-cache/Architectures.hpp").read_text()
        dyld = (BASE / "src/dyld.cpp").read_text()

        self.assertIn('"dyld_v1   ppc64"', source)
        self.assertIn("dyld::walkImages<ppc64>(cache, callback)", source)
        self.assertNotIn('"dyld_v1   ppc64"', pristine)
        self.assertIn("struct ppc64", architectures)
        self.assertIn("typedef Pointer64<BigEndian>", architectures)
        self.assertIn('#define ARCH_CACHE_MAGIC\t"dyld_v1   ppc64"', dyld)

    def test_patch_and_provenance_are_bounded(self):
        patch = PATCH.read_text()
        self.assertEqual(patch.count("--- a/"), 2)
        self.assertEqual(patch.count("+++ b/"), 2)
        self.assertIn(
            "src/powerpc/dyld-132.13/dyld.xcodeproj/project.pbxproj",
            patch,
        )
        self.assertIn(
            "src/powerpc/dyld-132.13/launch-cache/dsc_iterator.cpp",
            patch,
        )
        self.assertEqual(patch.count('+\t\t\t\tARCHS = "ppc ppc64";'), 2)
        self.assertEqual(patch.count('+"dyld_v1   ppc64"'), 0)
        self.assertIn(
            '+\telse if ( strcmp((char*)cache, "dyld_v1   ppc64") == 0 ) ',
            patch,
        )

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
            "6430c188ac9caf2180bba90196d859319d1dea23",
        )


if __name__ == "__main__":
    unittest.main()
