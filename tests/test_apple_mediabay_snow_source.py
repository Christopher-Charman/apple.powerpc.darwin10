"""Source/API guard for promoted AppleMediaBay PowerPC source."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/AppleMediaBay-102.3.1"
DONOR_PATH = "src/releases/10.5.8/AppleMediaBay-102.3.1"
ACTIVE = ROOT / ACTIVE_PATH
DONOR = ROOT / DONOR_PATH
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
ATA = ROOT / "src/powerpc/IOATAFamily-251.0.1"
KEYLARGO = ROOT / "src/powerpc/AppleKeyLargo-172.3.1"
MANIFEST = ROOT / "patches/AppleMediaBay-102.3.1-ppc-arch.json"

ACTIVE_TREE = "dd2817150531846230775bd012e99a9fe3d8abe5"
DONOR_TREE = "adc63cb839c28807c76bc06e41515f0f42073d00"
PROJECT = "AppleMediaBay.xcodeproj/project.pbxproj"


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


class AppleMediaBayPromotionTests(unittest.TestCase):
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

    def test_snow_macio_and_service_contracts_exist(self):
        macio_device = (
            XNU / "iokit/IOKit/platform/AppleMacIODevice.h"
        ).read_text(encoding="latin-1")
        service = (XNU / "iokit/IOKit/IOService.h").read_text(
            encoding="latin-1"
        )

        self.assertIn("virtual bool compareName", macio_device)
        self.assertIn("virtual IOReturn getResources", macio_device)
        for symbol in (
            "virtual IOService * probe",
            "virtual bool start",
            "virtual void stop",
            "virtual bool terminate",
            "virtual IOReturn messageClient",
            "virtual void PMinit",
            "virtual void PMstop",
            "virtual void joinPMtree",
            "virtual IOReturn registerPowerDriver",
            "virtual IOReturn setPowerState",
        ):
            self.assertIn(symbol, service)

    def test_snow_ata_media_bay_contracts_exist(self):
        ata_types = (ATA / "IOATATypes.h").read_text(encoding="latin-1")
        self.assertIn("kATAMediaBaySocketString", ata_types)
        self.assertIn("kATARemovedEvent", ata_types)

        nub = (ACTIVE / "AppleMediaBayATANub.cpp").read_text(
            encoding="latin-1"
        )
        self.assertIn("kATAMediaBaySocketString", nub)
        self.assertIn("kATARemovedEvent", nub)
        self.assertIn("AppleMacIODevice", nub)

    def test_active_keylargo_implements_power_media_bay(self):
        source = (KEYLARGO / "AppleKeyLargo.cpp").read_text(
            encoding="latin-1"
        )
        media = (ACTIVE / "AppleMediaBay.cpp").read_text(
            encoding="latin-1"
        )

        self.assertIn('withCString("powerMediaBay")', source)
        self.assertIn("AppleKeyLargo::powerMediaBay", source)
        self.assertIn('withCString("powerMediaBay")', media)
        self.assertIn("callPlatformFunction(powerMediaBay", media)

    def test_manifest_records_metadata_only_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], ACTIVE_TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], DONOR_TREE)
        self.assertEqual(manifest["mutation"], "xcode-build-settings-only")
        self.assertEqual(manifest["source_blob_mutation"], "none")
        self.assertEqual(manifest["changed_files"], [PROJECT])


if __name__ == "__main__":
    unittest.main()
