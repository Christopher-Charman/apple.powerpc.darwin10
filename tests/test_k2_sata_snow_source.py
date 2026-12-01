"""Source/API guards for promoted K2 SATA PowerPC sources."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
ATA = ROOT / "src/powerpc/IOATAFamily-251.0.1"
PCI = ROOT / "src/powerpc/IOPCIFamily-144"

CONTROLLER = ROOT / "src/powerpc/AppleK2SATA-104.3.2"
ROOT_DRIVER = ROOT / "src/powerpc/AppleK2SATARoot-105.2.2"

CONTROLLER_TREE = "4e26e27091a0ebc97ec754a5215bb4a59014b290"
ROOT_TREE = "bd6f18082295edfd7ce13ece9a6c4af9c01409e8"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


class K2SATAPromotionTests(unittest.TestCase):
    def test_active_trees_are_exact_donors(self):
        for active, donor, tree in (
            (
                "src/powerpc/AppleK2SATA-104.3.2",
                "src/releases/10.5.8/AppleK2SATA-104.3.2",
                CONTROLLER_TREE,
            ),
            (
                "src/powerpc/AppleK2SATARoot-105.2.2",
                "src/releases/10.5.8/AppleK2SATARoot-105.2.2",
                ROOT_TREE,
            ),
        ):
            self.assertEqual(git_object(active), tree)
            self.assertEqual(git_object(donor), tree)

    def test_existing_projects_are_ppc_only(self):
        controller = (
            CONTROLLER / "AppleK2SATA.pbproj/project.pbxproj"
        ).read_text(encoding="latin-1")
        root_project = (
            ROOT_DRIVER / "AppleK2SATARoot.pbproj/project.pbxproj"
        ).read_text(encoding="latin-1")

        self.assertIn("VALID_ARCHS = ppc;", controller)
        self.assertIn('OTHER_CFLAGS = "-mno-string";', controller)
        self.assertIn("VALID_ARCHS = ppc;", root_project)
        self.assertIn('OTHER_CFLAGS = "-D_BIG_ENDIAN";', root_project)

    def test_controller_root_provider_chain_is_preserved(self):
        controller_project = (
            CONTROLLER / "AppleK2SATA.pbproj/project.pbxproj"
        ).read_text(encoding="latin-1")
        root_source = (
            ROOT_DRIVER / "AppleK2SATARoot.cpp"
        ).read_text(encoding="latin-1")
        root_header = (
            ROOT_DRIVER / "AppleK2SATARoot.h"
        ).read_text(encoding="latin-1")

        self.assertIn("<string>AppleK2SATADevice</string>", controller_project)
        self.assertIn("new AppleK2SATADevice", root_source)
        self.assertIn("class AppleK2SATADevice : public IOService", root_header)
        self.assertIn("class AppleK2SATAIC : public IOInterruptController", root_header)

    def test_snow_ioata_contract_covers_controller_overrides(self):
        controller = (CONTROLLER / "AppleK2SATA.h").read_text(
            encoding="latin-1"
        )
        ioata = (ATA / "IOATAController.h").read_text(encoding="latin-1")
        pciata = (ATA / "IOPCIATA.h").read_text(encoding="latin-1")

        for symbol in (
            "provideBusInfo",
            "selectConfig",
            "getConfig",
            "executeCommand",
            "handleDeviceInterrupt",
            "handleTimeout",
            "checkTimeout",
            "synchronousIO",
            "selectDevice",
            "issueCommand",
            "softResetBus",
            "startDMA",
            "registerAccess",
            "selectIOTiming",
            "configureTFPointers",
        ):
            self.assertIn(symbol, controller)
            self.assertTrue(symbol in ioata or symbol in pciata, symbol)

    def test_snow_interrupt_controller_ppc32_abi_matches_root(self):
        interrupt = (
            XNU / "iokit/IOKit/IOInterruptController.h"
        ).read_text(encoding="latin-1")
        root_header = (
            ROOT_DRIVER / "AppleK2SATARoot.h"
        ).read_text(encoding="latin-1")

        self.assertIn("typedef long IOInterruptVectorNumber;", interrupt)
        for symbol in (
            "vectorCanBeShared",
            "initVector",
            "disableVectorHard",
            "enableVector",
        ):
            self.assertIn(symbol, interrupt)
            self.assertIn(symbol, root_header)

    def test_snow_pci_contract_covers_root_operations(self):
        pci = (PCI / "IOKit/pci/IOPCIDevice.h").read_text(
            encoding="latin-1"
        )
        root_source = (
            ROOT_DRIVER / "AppleK2SATARoot.cpp"
        ).read_text(encoding="latin-1")

        self.assertIn("setBusMasterEnable", pci)
        self.assertIn("setBusMasterEnable", root_source)
        self.assertIn("mapDeviceMemoryWithIndex", root_source)

    def test_manifests_record_identity_preserving_promotion(self):
        for path, tree in (
            ("patches/AppleK2SATA-104.3.2-snow-source.json", CONTROLLER_TREE),
            ("patches/AppleK2SATARoot-105.2.2-snow-source.json", ROOT_TREE),
        ):
            manifest = json.loads((ROOT / path).read_text())
            self.assertEqual(manifest["source_tree_sha"], tree)
            self.assertEqual(manifest["recovered_source_tree_sha"], tree)
            self.assertEqual(manifest["mutation"], "none")


if __name__ == "__main__":
    unittest.main()
