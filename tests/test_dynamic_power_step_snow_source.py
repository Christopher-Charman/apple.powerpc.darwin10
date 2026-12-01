"""Source/API guard for promoted DynamicPowerStep PowerPC source."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/DynamicPowerStep-1.6.0"
DONOR_PATH = "src/releases/10.5.8/DynamicPowerStep-1.6.0"
ACTIVE = ROOT / ACTIVE_PATH

CONFIGD = ROOT / "src/releases/10.6.8/configd-293.8"
IOKITUSER = ROOT / "src/releases/10.6.8/IOKitUser-514.16.50"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
MANIFEST = ROOT / "patches/DynamicPowerStep-1.6.0-ppc-arch.json"

ACTIVE_TREE = "eac21b919113fa6b62096b3cb02e486be70a6929"
DONOR_TREE = "19caaba7efe55b28c0c9e0f06a411afb83659206"
PROJECT = "DynamicPowerStep.pbproj/project.pbxproj"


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


class DynamicPowerStepPromotionTests(unittest.TestCase):
    def test_active_and_donor_tree_identities(self):
        self.assertEqual(git_object(ACTIVE_PATH), ACTIVE_TREE)
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)

    def test_only_project_metadata_differs(self):
        active = tree_blobs(ACTIVE_PATH)
        donor = tree_blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))
        changed = {name for name in active if active[name] != donor[name]}
        self.assertEqual(changed, {PROJECT})
        self.assertEqual(
            active["DynamicPowerStep.c"],
            donor["DynamicPowerStep.c"],
        )

    def test_project_explicitly_selects_ppc(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        self.assertEqual(
            sum(line.strip() == "ARCHS = ppc;" for line in project.splitlines()),
            1,
        )
        self.assertEqual(
            sum(
                line.strip() == "VALID_ARCHS = ppc;"
                for line in project.splitlines()
            ),
            1,
        )
        source = (ACTIVE / "DynamicPowerStep.c").read_text(
            encoding="latin-1"
        )
        self.assertIn("#ifndef __ppc__", source)
        self.assertIn("Return immediately if not on PowerPC.", source)

    def test_snow_configd_private_contract_is_present(self):
        sc = CONFIGD / "SystemConfiguration.fproj"
        plugin = (sc / "SCDPlugin.h").read_text(encoding="latin-1")
        validation = (sc / "SCValidation.h").read_text(encoding="latin-1")
        store = (sc / "SCDynamicStore.h").read_text(encoding="latin-1")
        source = (ACTIVE / "DynamicPowerStep.c").read_text(
            encoding="latin-1"
        )

        self.assertIn("SCDynamicStoreBundleLoadFunction", plugin)
        self.assertIn("CFBundleRef", plugin)
        self.assertIn("Boolean", plugin)
        self.assertIn("void load(CFBundleRef bundle, Boolean bundleVerbose)", source)

        self.assertIn("isA_CFDictionary", validation)
        self.assertIn("isA_CFNumber", validation)
        self.assertIn("isA_CFDictionary", source)
        self.assertIn("isA_CFNumber", source)

        for symbol in (
            "SCDynamicStoreCreate",
            "SCDynamicStoreSetNotificationKeys",
            "SCDynamicStoreCreateRunLoopSource",
            "SCDynamicStoreCopyValue",
        ):
            self.assertIn(symbol, store)
            self.assertIn(symbol, source)

    def test_snow_iopm_contract_is_present(self):
        public = (
            IOKITUSER / "pwr_mgt.subproj/IOPMLib.h"
        ).read_text(encoding="latin-1")
        private = (
            IOKITUSER / "pwr_mgt.subproj/IOPMLibPrivate.h"
        ).read_text(encoding="latin-1")
        iopm = (
            XNU / "iokit/IOKit/pwr_mgt/IOPM.h"
        ).read_text(encoding="latin-1")
        source = (ACTIVE / "DynamicPowerStep.c").read_text(
            encoding="latin-1"
        )

        for symbol in (
            "IOPMFindPowerManagement",
            "IOPMSetAggressiveness",
        ):
            self.assertIn(symbol, public)
            self.assertIn(symbol, source)

        for symbol in (
            "IOPMFeatureIsAvailable",
            "kIOPMDynamicStoreSettingsKey",
            "kIOPMReduceSpeedKey",
            "kIOPMDynamicPowerStepKey",
        ):
            self.assertIn(symbol, private)
            self.assertIn(symbol, source)

        self.assertIn("kPMSetProcessorSpeed", iopm)
        self.assertIn("kPMSetProcessorSpeed", source)

    def test_snow_iokit_notification_contract_is_present(self):
        lib = (IOKITUSER / "IOKitLib.h").read_text(encoding="latin-1")
        source = (ACTIVE / "DynamicPowerStep.c").read_text(
            encoding="latin-1"
        )
        for symbol in (
            "IORegistryEntryFromPath",
            "IONotificationPortCreate",
            "IONotificationPortGetRunLoopSource",
            "IOServiceAddInterestNotification",
            "IOObjectRelease",
            "IONotificationPortDestroy",
            "IOMasterPort",
        ):
            self.assertIn(symbol, lib)
            self.assertIn(symbol, source)

    def test_manifest_records_project_only_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], ACTIVE_TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], DONOR_TREE)
        self.assertEqual(manifest["mutation"], "legacy-project-build-settings-only")
        self.assertEqual(manifest["source_blob_mutation"], "none")
        self.assertEqual(manifest["changed_files"], [PROJECT])


if __name__ == "__main__":
    unittest.main()
