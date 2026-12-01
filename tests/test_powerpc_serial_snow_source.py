"""Source/API guard for promoted PowerPC SCC and RS-232 serial drivers."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERIAL = ROOT / "src/powerpc/IOSerialFamily-56/IOSerialFamily.kmodproj"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
PROJECTS = {
    "AppleRS232Serial-130.2.7": {
        "project": "AppleRS232Serial.xcode/project.pbxproj",
        "manifest": "patches/AppleRS232Serial-130.2.7-ppc-arch.json",
        "product": "AppleRS574Serial",
        "constraints": 1,
    },
    "AppleSCCSerial-132.4.2": {
        "project": "AppleSCCSerial.xcode/project.pbxproj",
        "manifest": "patches/AppleSCCSerial-132.4.2-ppc-arch.json",
        "product": "AppleSCCSerial",
        "constraints": 3,
    },
}


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path], cwd=str(ROOT),
        universal_newlines=True
    ).strip()


def tree_blobs(path):
    out = subprocess.check_output(
        ["git", "ls-tree", "-r", "HEAD:" + path], cwd=str(ROOT),
        universal_newlines=True
    )
    result = {}
    for line in out.splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[name] = (mode, sha)
    return result


class PowerPCSerialPromotionTests(unittest.TestCase):
    def test_tree_identities_and_metadata_only_deltas(self):
        for project, meta in PROJECTS.items():
            active_path = "src/powerpc/" + project
            donor_path = "src/releases/10.5.8/" + project
            manifest = json.loads(
                (ROOT / meta["manifest"]).read_text(encoding="utf-8")
            )
            self.assertEqual(git_object(active_path), manifest["source_tree_sha"])
            self.assertEqual(
                git_object(donor_path), manifest["recovered_source_tree_sha"]
            )
            active = tree_blobs(active_path)
            donor = tree_blobs(donor_path)
            self.assertEqual(set(active), set(donor))
            changed = {n for n in active if active[n] != donor[n]}
            self.assertEqual(changed, {meta["project"]})
            for name in active:
                if name.endswith((".cpp", ".h", ".c", ".s", ".S")):
                    self.assertEqual(active[name], donor[name], name)

    def test_serial_targets_are_ppc_constrained(self):
        for project, meta in PROJECTS.items():
            p = ROOT / "src/powerpc" / project / meta["project"]
            source = p.read_text(encoding="latin-1")
            self.assertIn("PRODUCT_NAME = " + meta["product"] + ";", source)
            self.assertEqual(
                sum(
                    line.strip() == "VALID_ARCHS = ppc;"
                    for line in source.splitlines()
                ),
                meta["constraints"],
            )

    def test_ioserial_sync_surface_is_present(self):
        header = (SERIAL / "IOSerialDriverSync.h").read_text(encoding="latin-1")
        self.assertIn("class IOSerialDriverSync : public IOService", header)
        for symbol in (
            "acquirePort", "releasePort", "executeEvent",
            "requestEvent", "enqueueData", "dequeueData",
        ):
            self.assertIn(symbol, header)
        for project, source_name in (
            ("AppleRS232Serial-130.2.7", "AppleRS232Serial.h"),
            ("AppleSCCSerial-132.4.2", "PPCSerialPort.h"),
        ):
            source = (ROOT / "src/powerpc" / project / source_name).read_text(
                encoding="latin-1"
            )
            self.assertIn("IOSerialDriverSync.h", source)

    def test_snow_macio_dbdma_and_pm_contracts_are_present(self):
        macio = (
            XNU / "iokit/IOKit/platform/AppleMacIODevice.h"
        ).read_text(encoding="latin-1")
        dbdma = (
            XNU / "iokit/IOKit/ppc/IODBDMA.h"
        ).read_text(encoding="latin-1")
        service = (
            XNU / "iokit/IOKit/IOService.h"
        ).read_text(encoding="latin-1")
        self.assertIn("class AppleMacIODevice : public IOService", macio)
        for symbol in (
            "IODBDMAStart", "IODBDMAStop", "IODBDMAReset",
            "IODBDMAPause", "IODBDMAContinue", "IODBDMAFlush",
            "IOMakeDBDMADescriptor",
        ):
            self.assertIn(symbol, dbdma)
        for symbol in (
            "waitForService", "serviceMatching",
            "registerPowerDriver", "setPowerState",
        ):
            self.assertIn(symbol, service)

        combined = "\n".join(
            p.read_text(encoding="latin-1")
            for p in (
                ROOT / "src/powerpc/AppleRS232Serial-130.2.7/AppleRS232Serial.cpp",
                ROOT / "src/powerpc/AppleRS232Serial-130.2.7/AppleRS232Power.cpp",
                ROOT / "src/powerpc/AppleSCCSerial-132.4.2/PPCSerialPort.cpp",
                ROOT / "src/powerpc/AppleSCCSerial-132.4.2/SccChipPrimatives.cpp",
                ROOT / "src/powerpc/AppleSCCSerial-132.4.2/AppleSCCModem.cpp",
            )
        )
        for symbol in (
            "AppleMacIODevice", "IODBDMA", "registerPowerDriver",
            "setPowerState", "callPlatformFunction",
        ):
            self.assertIn(symbol, combined)

    def test_manifests_record_build_metadata_only(self):
        for project, meta in PROJECTS.items():
            manifest = json.loads(
                (ROOT / meta["manifest"]).read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["mutation"], "project-build-settings-only")
            self.assertEqual(manifest["source_blob_mutation"], "none")
            self.assertEqual(manifest["changed_files"], [meta["project"]])
            self.assertEqual(
                manifest["architecture"]["constraint_count"],
                meta["constraints"],
            )


if __name__ == "__main__":
    unittest.main()
