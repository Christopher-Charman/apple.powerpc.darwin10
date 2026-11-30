"""Source-only guard for the Leopard-supported PPC64 libsmb.a restoration."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = "smb-431.11"
PROJECT = ROOT / "src/powerpc" / COMPONENT / "smb.xcodeproj/project.pbxproj"
MANIFEST = ROOT / "patches/smb-431.11-libsmb-ppc64.json"

LIBSMB_CONFIGS = (
    "45329CD609E23B4200B4975E",
    "45329CD709E23B4200B4975E",
)
PPC32_PRODUCTS = ("mount_smbfs", "smbutil", "smbfs", "load_smbfs")


def config_block(text: str, config_id: str) -> str:
    match = re.search(
        r"^\t\t" + re.escape(config_id) + r"\b.*?^\t\t};$",
        text,
        re.M | re.S,
    )
    if not match:
        raise AssertionError("missing configuration " + config_id)
    return match.group(0)


class SMBLibsmbPPC64Tests(unittest.TestCase):
    def test_lineage_and_source_pins(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "4c8663dbb19ef7afb891e6fb5b141e8749a01fbc")
        self.assertEqual(manifest["upstream_commit"], "b47c7310b1791f1c1e0d9783eba37fb01673dbf6")
        self.assertEqual(manifest["predecessor_commit"], "91f35b3eb0b2445137005c97a04da6482e0c2a11")
        self.assertEqual(manifest["ppc64_scope"], list(LIBSMB_CONFIGS))

    def test_only_libsmb_configs_restore_ppc64(self):
        text = PROJECT.read_text()
        for config_id in LIBSMB_CONFIGS:
            block = config_block(text, config_id)
            self.assertIn("PRODUCT_NAME = smb;", block)
            self.assertIn(
                'ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "ppc i386 ppc64 x86_64";',
                block,
            )
            self.assertIn('VALID_ARCHS = "i386 ppc ppc64 x86_64";', block)

        self.assertIn(
            '45329CD509E23B4200B4975E /* Build configuration list for PBXNativeTarget "libsmb.a" */',
            text,
        )

    def test_filesystem_and_helper_products_remain_ppc32(self):
        text = PROJECT.read_text()
        entries = re.findall(
            r'/\* ([^*]+) \*/ = \{\s+isa = XCBuildConfiguration;\s+buildSettings = \{(.*?)\};\s+name = [^;]+;',
            text,
            re.S,
        )
        for product in PPC32_PRODUCTS:
            relevant = [
                settings for _, settings in entries
                if "PRODUCT_NAME = %s;" % product in settings
                and 'VALID_ARCHS = "ppc i386 x86_64";' in settings
            ]
            self.assertGreaterEqual(len(relevant), 2, product)
            for settings in relevant:
                self.assertNotIn('VALID_ARCHS = "ppc i386 ppc64 x86_64";', settings)
                self.assertNotIn('VALID_ARCHS = "i386 ppc ppc64 x86_64";', settings)


if __name__ == "__main__":
    unittest.main()
