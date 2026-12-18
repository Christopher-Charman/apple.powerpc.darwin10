"""Contract for MacRISC2 project materialization and IOPlatformFunction dependency closure."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/AppleMacRISC2PE-187.0.5"
DONOR = ROOT / "src/releases/10.5.8/AppleMacRISC2PE-187.0.5"
MANIFEST = ROOT / "patches/AppleMacRISC2PE-187.0.5-ioplatformfunction-snow-source.json"
DONOR_TREE = "3f27ade4fda1d317cd8e38fd9ac78594a6d89cb8"
ACTIVE_TREE = "28284ca57517a9e8e3b1a117ea9c9a21311911ab"
COMMIT = "a47009027ed6522bf20bf0c367519bfd0450d251"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT), universal_newlines=True,
    ).strip()


class IOPlatformFunctionDependencyTests(unittest.TestCase):
    def test_active_and_donor_project_identities_are_pinned(self):
        self.assertEqual(git_object("src/powerpc/AppleMacRISC2PE-187.0.5"), ACTIVE_TREE)
        self.assertEqual(git_object("src/releases/10.5.8/AppleMacRISC2PE-187.0.5"), DONOR_TREE)

    def test_embedded_target_is_ppc_root_kext(self):
        project = (ACTIVE / "AppleMacRISC2PE.xcodeproj/project.pbxproj").read_text(encoding="latin-1")
        self.assertIn('name = IOPlatformFunction;', project)
        self.assertIn('MODULE_NAME = com.apple.driver.IOPlatformFunction;', project)
        self.assertIn('MODULE_VERSION = 1.8.7d5;', project)
        self.assertIn('VALID_ARCHS = ppc;', project)
        self.assertIn('OTHER_CFLAGS = "-D_BIG_ENDIAN";', project)
        self.assertIn('IOPlatformFunction.cpp in Sources', project)
        self.assertIn('IOPlatformFunctionDriver.cpp in Sources', project)
        self.assertIn('<string>IOPlatformFunctionNub</string>', project)
        self.assertIn('<string>Root</string>', project)

    def test_snow_consumers_require_bundle_and_share_api(self):
        sensor = (
            ROOT / "src/powerpc/AppleHWSensor-193/AppleHWSensor.pbproj/project.pbxproj"
        ).read_text(encoding="latin-1")
        i2c_project = (
            ROOT / "src/powerpc/IOI2CFamily-111.0.2/IOI2CFamily.xcodeproj/project.pbxproj"
        ).read_text(encoding="latin-1")
        impl_h = (ACTIVE / "IOPlatformFunction/IOPlatformFunction.h").read_text(encoding="latin-1")
        sensor_h = (
            ROOT / "src/powerpc/AppleHWSensor-193/IOPlatformFunction.h"
        ).read_text(encoding="latin-1")
        i2c_h = (
            ROOT / "src/powerpc/IOI2CFamily-111.0.2/I2CFamily/IOPlatformFunction.h"
        ).read_text(encoding="latin-1")

        self.assertIn("com.apple.driver.IOPlatformFunction", sensor)
        self.assertIn("com.apple.driver.IOPlatformFunction", i2c_project)
        for symbol in (
            "kCommandMaskandCompare",
            "withPlatformDoFunction",
            "getCommandIterator",
            "getNextCommand",
            "platformFunctionMatch",
        ):
            self.assertIn(symbol, impl_h)
            self.assertIn(symbol, sensor_h)
            self.assertIn(symbol, i2c_h)

    def test_manifest_limits_acceptance_to_ioplatformfunction(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], DONOR_TREE)
        self.assertEqual(manifest["upstream_commit"], COMMIT)
        self.assertEqual(manifest["mutation"], "none")
        self.assertEqual(manifest["reviewed_target"]["name"], "IOPlatformFunction")
        self.assertIn("remain unaccepted", manifest["project_scope_boundary"])


if __name__ == "__main__":
    unittest.main()
