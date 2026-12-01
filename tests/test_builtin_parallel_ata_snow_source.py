"""Source/API guards for built-in PowerPC parallel ATA sources."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ATA = ROOT / "src/powerpc/IOATAFamily-251.0.1"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"

KAUAI = ROOT / "src/powerpc/AppleKauaiATA-121.3.4"
KEYLARGO = ROOT / "src/powerpc/KeyLargoATA-111.3.1"

KAUAI_TREE = "77de893402fa465d39036a59b8fc79aaa629fb87"
KEYLARGO_TREE = "0ee9fd8cfc0b3542bdb1cf73f65d410098eebbab"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


class BuiltinParallelATAPromotionTests(unittest.TestCase):
    def test_active_trees_are_exact_donors(self):
        for active, donor, tree in (
            (
                "src/powerpc/AppleKauaiATA-121.3.4",
                "src/releases/10.5.8/AppleKauaiATA-121.3.4",
                KAUAI_TREE,
            ),
            (
                "src/powerpc/KeyLargoATA-111.3.1",
                "src/releases/10.5.8/KeyLargoATA-111.3.1",
                KEYLARGO_TREE,
            ),
        ):
            self.assertEqual(git_object(active), tree)
            self.assertEqual(git_object(donor), tree)

    def test_projects_are_ppc_valid(self):
        kauai = (
            KAUAI / "AppleKauaiATA.xcodeproj/project.pbxproj"
        ).read_text(encoding="latin-1")
        keylargo = (
            KEYLARGO / "KeyLargoATA.xcodeproj/project.pbxproj"
        ).read_text(encoding="latin-1")

        self.assertGreaterEqual(kauai.count("VALID_ARCHS = ppc;"), 4)
        self.assertGreaterEqual(keylargo.count("VALID_ARCHS = ppc;"), 4)
        self.assertIn("MODULE_NAME = com.apple.driver.AppleKauaiATA;", kauai)
        self.assertIn("MODULE_NAME = com.apple.driver.KeyLargoATA;", keylargo)

    def test_snow_macioata_contract_covers_common_overrides(self):
        macio = (ATA / "MacIOATA.h").read_text(encoding="latin-1")
        ioata = (ATA / "IOATAController.h").read_text(encoding="latin-1")

        kauai_h = (KAUAI / "AppleKauaiATA.h").read_text(encoding="latin-1")
        key_h = (KEYLARGO / "KeyLargoATA.h").read_text(encoding="latin-1")

        for symbol in (
            "provideBusInfo",
            "selectConfig",
            "getConfig",
            "configureTFPointers",
            "handleDeviceInterrupt",
            "synchronousIO",
            "selectDevice",
            "handleBusReset",
            "determineATAPIState",
            "processDMAInterrupt",
        ):
            self.assertIn(symbol, kauai_h)
            self.assertIn(symbol, key_h)
            self.assertTrue(symbol in macio or symbol in ioata, symbol)

    def test_kauai_extra_macioata_methods_exist(self):
        macio = (ATA / "MacIOATA.h").read_text(encoding="latin-1")
        ioata = (ATA / "IOATAController.h").read_text(encoding="latin-1")
        kauai_h = (KAUAI / "AppleKauaiATA.h").read_text(encoding="latin-1")

        for symbol in (
            "allocDMAChannel",
            "createChannelCommands",
            "activateDMAEngine",
            "handleExecIO",
            "completeIO",
            "startTimer",
            "stopTimer",
        ):
            self.assertIn(symbol, kauai_h)
            self.assertTrue(symbol in macio or symbol in ioata, symbol)

    def test_kauai_polled_interface_matches_snow(self):
        snow = (XNU / "iokit/IOKit/IOPolledInterface.h").read_text(
            encoding="latin-1"
        )
        header = (KAUAI / "AppleKauaiATA.h").read_text(encoding="latin-1")

        for signature in (
            "probe(IOService * target)",
            "open( IOOptionBits state, IOMemoryDescriptor * buffer)",
            "close(IOOptionBits state)",
            "startIO(uint32_t",
            "checkForWork(void)",
        ):
            self.assertIn(signature, snow)
            self.assertIn(signature, header)

    def test_keylargo_provider_class_remains_in_snow(self):
        device = (
            XNU / "iokit/IOKit/platform/AppleMacIODevice.h"
        ).read_text(encoding="latin-1")
        source = (KEYLARGO / "KeyLargoATA.cpp").read_text(
            encoding="latin-1"
        )
        self.assertIn("class AppleMacIODevice : public IOService", device)
        self.assertIn("OSDynamicCast(AppleMacIODevice, provider", source)

    def test_ppc_dbdma_contract_remains_in_snow(self):
        dbdma = (XNU / "iokit/IOKit/ppc/IODBDMA.h").read_text(
            encoding="latin-1"
        )
        for symbol in (
            "IODBDMAChannelRegisters",
            "IODBDMADescriptor",
            "IODBDMAStart",
            "IODBDMAStop",
            "IODBDMAReset",
        ):
            self.assertIn(symbol, dbdma)

    def test_manifests_record_identity_preserving_promotion(self):
        for path, tree in (
            ("patches/AppleKauaiATA-121.3.4-snow-source.json", KAUAI_TREE),
            ("patches/KeyLargoATA-111.3.1-snow-source.json", KEYLARGO_TREE),
        ):
            manifest = json.loads((ROOT / path).read_text())
            self.assertEqual(manifest["source_tree_sha"], tree)
            self.assertEqual(manifest["recovered_source_tree_sha"], tree)
            self.assertEqual(manifest["mutation"], "none")


if __name__ == "__main__":
    unittest.main()
