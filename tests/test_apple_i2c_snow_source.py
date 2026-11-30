"""Contract for AppleI2C PPCI2CInterface companion-source promotion."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/AppleI2C-400.0.3"
DONOR = ROOT / "src/releases/10.5.8/AppleI2C-400.0.3"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
MANIFEST = ROOT / "patches/AppleI2C-400.0.3-snow-source.json"
TREE = "1ec00cff53444fce1999e382be93bfa66eddf607"
COMMIT = "24566fc9341f8ea6e7a7b77e1e3552e567814d2e"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT), universal_newlines=True,
    ).strip()


class AppleI2CSnowSourceTests(unittest.TestCase):
    def test_active_and_donor_trees_are_identical(self):
        self.assertEqual(git_object("src/powerpc/AppleI2C-400.0.3"), TREE)
        self.assertEqual(git_object("src/releases/10.5.8/AppleI2C-400.0.3"), TREE)

    def test_apple_i2c_implements_and_publishes_legacy_interface(self):
        project = (ACTIVE / "AppleI2C.pbproj/project.pbxproj").read_text(encoding="latin-1")
        header = (ACTIVE / "PPCI2CInterface.h").read_text(encoding="latin-1")
        source = (ACTIVE / "PPCI2CInterface.cpp").read_text(encoding="latin-1")

        self.assertIn("MODULE_NAME = com.apple.driver.AppleI2C;", project)
        self.assertIn("MODULE_VERSION = 4.0.0d2;", project)
        self.assertIn("<string>Root</string>", project)
        self.assertIn("<string>PPCI2CInterface</string>", project)
        self.assertIn("class PPCI2CInterface : public IOService", header)
        self.assertIn("publishResource(getResourceName(), this", source)
        for symbol in (
            "openI2CBus",
            "closeI2CBus",
            "setCombinedMode",
            "setStandardSubMode",
            "readI2CBus",
            "writeI2CBus",
        ):
            self.assertIn(symbol, header)
            self.assertIn(symbol, source)

    def test_snow_sources_still_consume_ppci2cinterface(self):
        graphics = (
            ROOT / "src/powerpc/IOGraphics-392.1/IOGraphicsFamily/IOFramebuffer.cpp"
        ).read_text(encoding="latin-1")
        i2c_user = (
            ROOT / "src/powerpc/IOI2CFamily-111.0.2/IOI2CUser/IOI2C.c"
        ).read_text(encoding="latin-1")
        sensor = (
            ROOT / "src/powerpc/AppleHWSensor-193/Info-AppleAD741x.plist"
        ).read_text(encoding="latin-1")
        macrisc4 = (
            ROOT / "src/releases/10.5.8/AppleMacRISC4PE-204.0.9/MacRISC4CPU.cpp"
        ).read_text(encoding="latin-1")

        self.assertIn("#include <IOKit/i2c/PPCI2CInterface.h>", graphics)
        self.assertIn('getProperty("PPCI2CInterface.i2c-uni-n")', graphics)
        self.assertIn('"PPCI2CInterface.i2c-uni-n"', i2c_user)
        self.assertIn('"PPCI2CInterface.i2c-mac-io"', i2c_user)
        self.assertIn("<string>PPCI2CInterface</string>", sensor)
        self.assertIn('#define kU3IIC "PPCI2CInterface.i2c-uni-n"', macrisc4)
        for symbol in (
            "openI2CBus",
            "closeI2CBus",
            "setCombinedMode",
            "setStandardSubMode",
            "readI2CBus",
            "writeI2CBus",
        ):
            self.assertIn(symbol, macrisc4)

    def test_snow_xnu_retains_legacy_driver_and_user_client_apis(self):
        service = (XNU / "iokit/IOKit/IOService.h").read_text(encoding="latin-1")
        user_client = (XNU / "iokit/IOKit/IOUserClient.h").read_text(encoding="latin-1")
        exports = (XNU / "config/IOKit.ppc.exports").read_text(encoding="latin-1")
        iokit_info = (
            XNU / "config/System.kext/PlugIns/IOKit6.0.kext/Info.plist"
        ).read_text(encoding="latin-1")
        libkern_info = (
            XNU / "config/System.kext/PlugIns/Libkern6.0.kext/Info.plist"
        ).read_text(encoding="latin-1")

        for symbol in (
            "waitForService",
            "serviceMatching",
            "mapDeviceMemoryWithIndex",
            "registerInterrupt",
            "unregisterInterrupt",
        ):
            self.assertIn(symbol, service)
        self.assertIn("getTargetAndMethodForIndex", user_client)
        self.assertIn("getTargetAndMethodForIndex", exports)
        self.assertIn("com.apple.kernel.iokit", iokit_info)
        self.assertIn("com.apple.kernel.libkern", libkern_info)

    def test_manifest_records_companion_source_and_boundaries(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["upstream_commit"], COMMIT)
        self.assertEqual(manifest["mutation"], "none")
        self.assertIn("ApplePMU", manifest["external_runtime_provider_boundary"])
        self.assertIn("AppleSMUDevice", manifest["external_runtime_provider_boundary"])
        self.assertIn("PPC64", manifest["architecture_boundary"])


if __name__ == "__main__":
    unittest.main()
