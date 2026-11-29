"""Source-only guard for the dyld-132.13 PPC64 main executable target."""

import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
BASE = ROOT / "src/powerpc/dyld-132.13"
PRISTINE = ROOT / "src/releases/10.6.8/dyld-132.13"
MANIFEST = ROOT / "patches/dyld-132.13-ppc64-main-target.json"
PATCH = ROOT / "patches/dyld-132.13-ppc64-main-target.patch"

DEBUG_ID = "F9D8C7DE087B087300E93EFB"
RELEASE_ID = "F9D8C7E0087B087300E93EFB"

EXPORTS_64 = {
    "_dyld_all_image_infos",
    "_dyld_shared_cache_ranges",
    "_error_string",
    "_dyld_fatal_error",
    "_dyldVersionString",
    "_dyldVersionNumber",
}


def config_block(text, config_id):
    return text.split(config_id, 1)[1].split("\t\t};", 1)[0]


def export_symbols(path):
    return {
        line.strip()
        for line in path.read_text().splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }


class DyldPPC64MainTargetTests(unittest.TestCase):
    def test_main_target_wires_ppc64_in_both_configurations(self):
        project = (BASE / "dyld.xcodeproj/project.pbxproj").read_text()
        pristine = (PRISTINE / "dyld.xcodeproj/project.pbxproj").read_text()

        for config_id in (DEBUG_ID, RELEASE_ID):
            block = config_block(project, config_id)
            self.assertIn("\t\t\t\t\tppc64,", block)
            self.assertIn("BASE_ADDRESS_ppc64 = 0x7fff5fc00000;", block)
            self.assertIn(
                'EXCEPTION_LIB_ppc64 = "-lgcc_eh";',
                block,
            )
            self.assertIn('PER_ARCH_CFLAGS_ppc64 = "-msoft-float";', block)
            self.assertIn(
                'EXPORTED_SYMBOLS_FILE = "$(SRCROOT)/src/dyld.exp";',
                block,
            )

            upstream_block = config_block(pristine, config_id)
            self.assertNotIn("BASE_ADDRESS_ppc64", upstream_block)
            self.assertNotIn("EXCEPTION_LIB_ppc64", upstream_block)
            self.assertNotIn("PER_ARCH_CFLAGS_ppc64", upstream_block)

    def test_snow_runtime_retains_ppc64_execution_contract(self):
        startup = (BASE / "src/dyldStartup.s").read_text()
        binder = (BASE / "src/stub_binding_helper.s").read_text()
        loader = (BASE / "src/ImageLoaderMachO.cpp").read_text()
        dyld = (BASE / "src/dyld.cpp").read_text()
        image_loader = (BASE / "src/ImageLoader.h").read_text()

        self.assertIn("#if __ppc__ || __ppc64__", startup)
        self.assertIn("#if __ppc__ || __ppc64__", binder)
        self.assertIn("ppc_thread_state64_t", loader)
        self.assertIn('#define ARCH_NAME\t\t\t"ppc64"', dyld)
        self.assertIn("#define ARCH_VALUE\t\t\tCPU_TYPE_POWERPC64", dyld)
        self.assertIn('#define ARCH_CACHE_MAGIC\t"dyld_v1   ppc64"', dyld)
        self.assertIn(
            "#define DYLD_SHARED_CACHE_SUPPORT (__ppc__ || __i386__ || __ppc64__ || __x86_64__)",
            image_loader,
        )

        t_darwin8 = (
            ROOT / "src/powerpc/gcc-5646/gcc/config/rs6000/t-darwin8"
        ).read_text()
        t_darwin = (
            ROOT / "src/powerpc/gcc-5646/gcc/config/rs6000/t-darwin"
        ).read_text()
        self.assertIn("MULTILIB_OPTIONS = m64", t_darwin8)
        self.assertIn("MULTILIB_DIRNAMES = ppc64", t_darwin8)
        self.assertIn("libgcc-ppc64.ver", t_darwin)
        self.assertIn("ppc64-fp.c", t_darwin)

    def test_snow_unified_export_file_matches_64bit_surface(self):
        self.assertEqual(export_symbols(BASE / "src/dyld.exp"), EXPORTS_64)

    def test_patch_is_bounded_to_main_target_project_wiring(self):
        patch = PATCH.read_text()
        self.assertIn(
            "src/powerpc/dyld-132.13/dyld.xcodeproj/project.pbxproj",
            patch,
        )
        self.assertEqual(patch.count("diff --git "), 1)
        self.assertEqual(patch.count("+\t\t\t\t\tppc64,"), 2)
        self.assertEqual(patch.count("+\t\t\t\tBASE_ADDRESS_ppc64 = 0x7fff5fc00000;"), 2)
        self.assertEqual(
            patch.count("+\t\t\t\tEXCEPTION_LIB_ppc64 = /usr/local/lib/dyld/libunwind.a;"),
            2,
        )
        self.assertEqual(
            patch.count('+\t\t\t\tPER_ARCH_CFLAGS_ppc64 = "-msoft-float";'),
            2,
        )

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
            "44dc411182f381377e8ae933db773a1f1d0071d2",
        )


if __name__ == "__main__":
    unittest.main()
