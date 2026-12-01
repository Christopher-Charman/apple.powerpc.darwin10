"""Source/API guard for promoted AppleThermal PowerPC source."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/AppleThermal-101.3.2"
DONOR_PATH = "src/releases/10.5.8/AppleThermal-101.3.2"
ACTIVE = ROOT / ACTIVE_PATH
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
I2C = ROOT / "src/powerpc/AppleI2C-400.0.3"
MANIFEST = ROOT / "patches/AppleThermal-101.3.2-ppc-arch.json"

ACTIVE_TREE = "02a1b90074b66735e3e5931ac0a0c06c485f8a16"
DONOR_TREE = "0b6f780f2600ac0fc1048964bc049b27bb5eeb99"
PROJECT = "AppleThermal.xcodeproj/project.pbxproj"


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


class AppleThermalPromotionTests(unittest.TestCase):
    def test_active_and_donor_tree_identities(self):
        self.assertEqual(git_object(ACTIVE_PATH), ACTIVE_TREE)
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)

    def test_only_xcode_project_differs(self):
        active = tree_blobs(ACTIVE_PATH)
        donor = tree_blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))
        changed = {name for name in active if active[name] != donor[name]}
        self.assertEqual(changed, {PROJECT})
        for name in active:
            if name.endswith((".cpp", ".h", ".c", ".s", ".S")):
                self.assertEqual(active[name], donor[name], name)

    def test_target_configs_explicitly_select_ppc(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        self.assertEqual(
            sum(line.strip() == "ARCHS = ppc;" for line in project.splitlines()),
            3,
        )
        self.assertEqual(
            sum(
                line.strip() == "VALID_ARCHS = ppc;"
                for line in project.splitlines()
            ),
            3,
        )

    def test_active_ppci2c_surface_covers_driver_calls(self):
        thermal = (ACTIVE / "AppleThermal.cpp").read_text(encoding="latin-1")
        interface = (I2C / "PPCI2CInterface.h").read_text(encoding="latin-1")

        self.assertIn("PPCI2CInterface.i2c-uni-n", thermal)
        self.assertIn("PPCI2CInterface.i2c-uni-n", interface)

        for symbol in (
            "openI2CBus",
            "setStandardMode",
            "setPollingMode",
            "writeI2CBus",
            "readI2CBus",
            "closeI2CBus",
        ):
            self.assertIn("interface->" + symbol, thermal)
            self.assertIn(symbol, interface)

    def test_snow_platform_device_tree_and_pm_contracts_exist(self):
        macio = (
            XNU / "iokit/IOKit/platform/AppleMacIODevice.h"
        ).read_text(encoding="latin-1")
        device_tree = (
            XNU / "iokit/IOKit/IODeviceTreeSupport.h"
        ).read_text(encoding="latin-1")
        service = (
            XNU / "iokit/IOKit/IOService.h"
        ).read_text(encoding="latin-1")
        thermal = (ACTIVE / "AppleThermal.cpp").read_text(encoding="latin-1")

        self.assertIn("class AppleMacIODevice : public IOService", macio)
        self.assertIn("IODTMatchNubWithKeys", device_tree)

        for symbol in (
            "waitForService",
            "resourceMatching",
            "joinPMtree",
            "registerPowerDriver",
            "setPowerState",
        ):
            self.assertIn(symbol, service)
            self.assertIn(symbol, thermal)

    def test_manifest_records_metadata_only_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], ACTIVE_TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], DONOR_TREE)
        self.assertEqual(manifest["mutation"], "xcode-build-settings-only")
        self.assertEqual(manifest["source_blob_mutation"], "none")
        self.assertEqual(manifest["changed_files"], [PROJECT])


if __name__ == "__main__":
    unittest.main()
