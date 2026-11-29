"""Source-only guard for DSPasswordServerPlugin PPC32 target wiring."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path(
    "DSPasswordServerPlugin-281.1/PasswordServerPlugin.xcodeproj/project.pbxproj"
)
PRISTINE = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
SNOW_DS = (
    ROOT
    / "src/powerpc/DirectoryService-621.12/DirectoryService.xcodeproj/project.pbxproj"
)
LEOPARD_DS = (
    ROOT
    / "src/releases/10.5.8/DirectoryService-514.25/DirectoryService.xcodeproj/project.pbxproj"
)
PATCH = ROOT / "patches/DSPasswordServerPlugin-281.1-ppc-targets.patch"
MANIFEST = ROOT / "patches/DSPasswordServerPlugin-281.1-ppc-targets.json"

OLD = '\t\t\t\tARCHS = "$(NATIVE_ARCH_ACTUAL)";'
NEW = "\t\t\t\tARCHS = ppc;"
PLUGIN_CONFIGS = (
    "AAA5BEB5088852E000082A77",
    "AAA5BEB6088852E000082A77",
    "AAA5BEB7088852E000082A77",
)
FRAMEWORK_CONFIGS = (
    "AAA5BEBD088852E000082A77",
    "AAA5BEBE088852E000082A77",
    "AAA5BEBF088852E000082A77",
)
SNOW_DAEMON_CONFIGS = (
    "6195752608D09448004DC9A3",
    "6195752708D09448004DC9A3",
    "6195752808D09448004DC9A3",
)


def config_block(text, config_id):
    return text.split(config_id, 1)[1].split("\t\t};", 1)[0]


class DSPasswordServerPPCTargetTests(unittest.TestCase):
    def test_exact_pristine_project_delta(self):
        pristine = PRISTINE.read_text()
        working = WORKING.read_text()

        self.assertEqual(pristine.count(OLD), 6)
        self.assertEqual(working, pristine.replace(OLD, NEW))

        expected = "".join(
            difflib.unified_diff(
                pristine.splitlines(keepends=True),
                working.splitlines(keepends=True),
                fromfile="a/src/powerpc/" + str(RELATIVE),
                tofile="b/src/powerpc/" + str(RELATIVE),
            )
        )
        self.assertEqual(PATCH.read_text(), expected)

    def test_plugin_and_framework_configs_are_ppc32(self):
        project = WORKING.read_text()

        for config_id in PLUGIN_CONFIGS + FRAMEWORK_CONFIGS:
            block = config_block(project, config_id)
            self.assertIn("ARCHS = ppc;", block)
            self.assertNotIn("NATIVE_ARCH_ACTUAL", block)
            self.assertIn("ppc", block)

        self.assertIn(
            'productReference = AABD3D090830037A00C77166 /* PasswordServer.dsplug */;',
            project,
        )
        self.assertIn(
            'productReference = AABD3D450830037A00C77166 /* PasswordServer.framework */;',
            project,
        )
        self.assertIn("/usr/sbin/DirectoryService", project)

    def test_directoryservice_consumer_is_not_ppc64(self):
        snow = SNOW_DS.read_text()
        leopard = LEOPARD_DS.read_text()

        for config_id in SNOW_DAEMON_CONFIGS:
            block = config_block(snow, config_id)
            self.assertIn("PRODUCT_NAME = DirectoryService;", block)
            self.assertIn("ppc", block)
            self.assertNotIn("ppc64", block)

        leopard_dev = config_block(leopard, "6195752608D09448004DC9A3")
        leopard_dep = config_block(leopard, "6195752708D09448004DC9A3")
        self.assertIn("ppc", leopard_dev)
        self.assertIn('VALID_ARCHS = "ppc i386";', leopard_dev)
        self.assertIn('VALID_ARCHS = "ppc i386";', leopard_dep)
        self.assertNotIn("ppc64", leopard_dev)
        self.assertNotIn("ppc64", leopard_dep)

    def test_existing_big_endian_reference_fix_remains(self):
        auth = (
            ROOT / "src/powerpc/DSPasswordServerPlugin-281.1/AuthFile.mm"
        ).read_text()
        self.assertIn("for ( idx = 0; idx < len / 2; idx++ )", auth)

    def test_provenance_is_pinned(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(
            manifest["source_tree_sha"],
            "fd9f9ee61f0f4862855eed74413347a6ad9ed3b2",
        )
        self.assertEqual(
            manifest["upstream_commit"],
            "df46f103d4712e066acb37a762258b811326640f",
        )
        self.assertEqual(
            manifest["directoryservice_donor_commit"],
            "310ba8e5163716c60b6bc3737c07c441326b5109",
        )
        self.assertEqual(
            manifest["powerpc_base_commit"],
            "0c5865e71176f2ac64b17523fd0f166dc4782608",
        )


if __name__ == "__main__":
    unittest.main()
