"""Source/API guard for promoted AppleFan PowerPC source."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/AppleFan-110.3.1"
DONOR_PATH = "src/releases/10.5.8/AppleFan-110.3.1"
ACTIVE = ROOT / ACTIVE_PATH
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
I2C = ROOT / "src/powerpc/AppleI2C-400.0.3"
IOI2C = ROOT / "src/powerpc/IOI2CFamily-111.0.2"
MANIFEST = ROOT / "patches/AppleFan-110.3.1-ppc-k2fan-arch.json"
PROJECT = "AppleFan.pbproj/project.pbxproj"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


def tree_blobs(path):
    output = subprocess.check_output(
        ["git", "ls-tree", "-r", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    )
    result = {}
    for line in output.splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[name] = (mode, sha)
    return result


class AppleFanPromotionTests(unittest.TestCase):
    def test_active_and_donor_tree_identities(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(git_object(ACTIVE_PATH), manifest["source_tree_sha"])
        self.assertEqual(git_object(DONOR_PATH), manifest["recovered_source_tree_sha"])

    def test_only_project_metadata_differs(self):
        active = tree_blobs(ACTIVE_PATH)
        donor = tree_blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))
        changed = {name for name in active if active[name] != donor[name]}
        self.assertEqual(changed, {PROJECT})
        for name in active:
            if name.endswith((".cpp", ".h", ".c", ".s", ".S")):
                self.assertEqual(active[name], donor[name], name)

    def test_all_five_kext_targets_are_ppc_constrained(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        self.assertEqual(
            sum(line.strip() == "VALID_ARCHS = ppc;" for line in project.splitlines()),
            5,
        )
        for product in (
            "AppleFan",
            "AppleK2Fan",
            "IOI2CADT746x",
            "AppleADM103x",
            "AppleADT746x",
        ):
            self.assertIn("PRODUCT_NAME = " + product + ";", project)

    def test_ppci2c_surface_covers_driver_calls(self):
        interface = (I2C / "PPCI2CInterface.h").read_text(encoding="latin-1")
        fan_sources = "\n".join(
            (ACTIVE / name).read_text(encoding="latin-1")
            for name in ("AppleFan.cpp", "AppleADM103x.cpp", "AppleADT746x.cpp")
        )
        self.assertIn("PPCI2CInterface.i2c-uni-n", interface)
        self.assertIn("PPCI2CInterface.i2c-uni-n", fan_sources)
        for symbol in ("openI2CBus", "readI2CBus", "writeI2CBus", "closeI2CBus"):
            self.assertIn(symbol, interface)
            self.assertIn(symbol, fan_sources)

    def test_ioi2cdevice_and_snow_pm_contracts_exist(self):
        i2c_device = (IOI2C / "I2CFamily/IOI2CDevice.h").read_text(encoding="latin-1")
        io_i2c_driver = (ACTIVE / "IOI2CADT746x.h").read_text(encoding="latin-1")
        service = (XNU / "iokit/IOKit/IOService.h").read_text(encoding="latin-1")
        fan = (ACTIVE / "AppleFan.cpp").read_text(encoding="latin-1")
        k2fan = (ACTIVE / "AppleK2Fan.cpp").read_text(encoding="latin-1")

        self.assertIn("class IOI2CDevice", i2c_device)
        self.assertIn("public IOI2CDevice", io_i2c_driver)
        for symbol in (
            "waitForService",
            "resourceMatching",
            "registerPowerDriver",
            "setPowerState",
        ):
            self.assertIn(symbol, service)
            self.assertTrue(symbol in fan or symbol in k2fan, symbol)
        self.assertIn("IOPlatformPlugin", k2fan)

    def test_manifest_records_metadata_only_mutation(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["mutation"], "project-build-settings-only")
        self.assertEqual(manifest["source_blob_mutation"], "none")
        self.assertEqual(manifest["changed_files"], [PROJECT])
        self.assertEqual(manifest["architecture"]["corrected_target"], "AppleK2Fan")


if __name__ == "__main__":
    unittest.main()
