"""Source-only guard for dyld-132.13 PPC64 libdyld slice restoration."""

import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
BASE = ROOT / "src/powerpc/dyld-132.13"
PROJECT = BASE / "dyld.xcodeproj/project.pbxproj"
LIBSYSTEM = ROOT / "src/powerpc/Libsystem-125.2.11/Makefile"
PATCH = ROOT / "patches/dyld-132.13-libdyld-ppc64.patch"
MANIFEST = ROOT / "patches/dyld-132.13-libdyld-ppc64.json"

DEBUG_ID = "F9D8C7E2087B087300E93EFB"
RELEASE_ID = "F9D8C7E4087B087300E93EFB"


def config_block(text, config_id):
    return text.split(config_id, 1)[1].split("\t\t};", 1)[0]


class DyldLibdyldPPC64Tests(unittest.TestCase):
    def test_debug_and_release_build_powerpc_slices(self):
        project = PROJECT.read_text()
        for config_id in (DEBUG_ID, RELEASE_ID):
            block = config_block(project, config_id)
            self.assertIn("ARCHS = (", block)
            self.assertIn("\t\t\t\t\tppc,", block)
            self.assertIn("\t\t\t\t\tppc64,", block)
            self.assertNotIn("\t\t\t\t\ti386,", block)
            self.assertNotIn("\t\t\t\t\tx86_64,", block)
            self.assertIn("PRODUCT_NAME = dyldapis;", block)

    def test_libsystem_requires_dyldapis_for_ppc64_arch_graph(self):
        source = LIBSYSTEM.read_text()
        self.assertIn("-ldyldapis", source)
        self.assertIn(".for A in $(RC_ARCHS)", source)
        self.assertIn("SEG1ADDR_ppc64 = 0xffffffffffff8000", source)
        self.assertIn("$(LINKDYLIB-$(F)-$(A))", source)

    def test_snow_libdyld_api_source_is_lp64_ppc64_aware(self):
        api = (BASE / "src/dyldAPIsInLibSystem.cpp").read_text()
        self.assertIn(
            "#define DYLD_SHARED_CACHE_SUPPORT (__ppc__ || __i386__ || __ppc64__ || __x86_64__)",
            api,
        )
        self.assertIn("#if __LP64__", api)
        self.assertIn("struct mach_header_64", api)

        binder = (BASE / "src/dyld_stub_binder.s").read_text()
        self.assertIn("#ifdef __i386__", binder)
        self.assertIn("#if __x86_64__", binder)
        self.assertNotIn("__ppc__", binder)
        self.assertNotIn("__ppc64__", binder)

    def test_patch_is_bounded_to_libdyld_project_wiring(self):
        patch = PATCH.read_text()
        self.assertEqual(patch.count("--- a/"), 1)
        self.assertEqual(patch.count("+++ b/"), 1)
        self.assertIn(
            "src/powerpc/dyld-132.13/dyld.xcodeproj/project.pbxproj",
            patch,
        )
        self.assertGreaterEqual(patch.count("+\t\t\t\t\tppc64,"), 2)
        self.assertNotIn("dsc_iterator.cpp", patch)
        self.assertNotIn("dyldAPIsInLibSystem.cpp", patch)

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
            manifest["donor_commit"],
            "038de1519d13a9bd83d8580aa41d84031a754a04",
        )
        self.assertEqual(
            manifest["powerpc_base_commit"],
            "cf564e3806b2eb587b665f1be96159043a70c506",
        )


if __name__ == "__main__":
    unittest.main()
