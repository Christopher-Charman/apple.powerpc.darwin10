"""Contract for AppleKeyLargo donor-to-working-source promotion."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/AppleKeyLargo-172.3.1"
DONOR = ROOT / "src/releases/10.5.8/AppleKeyLargo-172.3.1"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
IOPF = ROOT / "src/powerpc/AppleMacRISC2PE-187.0.5/IOPlatformFunction"
MANIFEST = ROOT / "patches/AppleKeyLargo-172.3.1-snow-source.json"
TREE = "68d7bb218f901a84316ca96561a2a1b11e6a6732"
COMMIT = "d53ef3af164ee7f3323a46f1db01846e233b0f33"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT), universal_newlines=True,
    ).strip()


class AppleKeyLargoSnowSourceTests(unittest.TestCase):
    def test_active_and_donor_trees_are_identical(self):
        self.assertEqual(git_object("src/powerpc/AppleKeyLargo-172.3.1"), TREE)
        self.assertEqual(git_object("src/releases/10.5.8/AppleKeyLargo-172.3.1"), TREE)

    def test_all_four_targets_remain_ppc_only(self):
        project = (ACTIVE / "AppleKeyLargo.xcodeproj/project.pbxproj").read_text(encoding="latin-1")
        for product in ("AppleKeyLargo", "AppleK2", "IOKeyLargo", "AppleK2Driver"):
            self.assertIn("PRODUCT_NAME = %s;" % product, project)
        self.assertGreaterEqual(project.count("ARCHS = ppc;"), 12)
        self.assertGreaterEqual(project.count("VALID_ARCHS = ppc;"), 12)

    def test_snow_xnu_retains_core_platform_contract(self):
        key_h = (ACTIVE / "KeyLargo.h").read_text(encoding="latin-1")
        key_cpp = (ACTIVE / "KeyLargo.cpp").read_text(encoding="latin-1")
        k2_cpp = (ACTIVE / "AppleK2.cpp").read_text(encoding="latin-1")
        macio_h = (XNU / "iokit/IOKit/platform/AppleMacIO.h").read_text(encoding="latin-1")
        service_h = (XNU / "iokit/IOKit/IOService.h").read_text(encoding="latin-1")
        dbdma_h = (XNU / "iokit/IOKit/ppc/IODBDMA.h").read_text(encoding="latin-1")

        self.assertIn("class KeyLargo : public AppleMacIO", key_h)
        for symbol in ("createNub", "processNub", "publishBelow"):
            self.assertIn(symbol, macio_h)
        for symbol in ("callPlatformFunction", "publishResource", "registerService", "joinPMtree"):
            self.assertIn(symbol, service_h)
        self.assertIn("IODBDMAChannelRegisters", dbdma_h)
        self.assertIn("IOPCIDevice", k2_cpp)
        self.assertIn("PlatformIsPortable", key_cpp)

    def test_ioplatformfunction_dependency_is_active_and_compatible(self):
        project = (ACTIVE / "Info-AppleKeyLargo.plist").read_text(encoding="latin-1")
        local_h = (ACTIVE / "IOPlatformFunction.h").read_text(encoding="latin-1")
        restored_h = (IOPF / "IOPlatformFunction.h").read_text(encoding="latin-1")

        self.assertIn("com.apple.driver.IOPlatformFunction", project)
        for symbol in (
            "withPlatformDoFunction",
            "getCommandIterator",
            "getNextCommand",
            "platformFunctionMatch",
        ):
            self.assertIn(symbol, local_h)
            self.assertIn(symbol, restored_h)
        self.assertIn("kCommandMaskandCompare", restored_h)

    def test_manifest_records_zero_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["upstream_commit"], COMMIT)
        self.assertEqual(manifest["mutation"], "none")


if __name__ == "__main__":
    unittest.main()
