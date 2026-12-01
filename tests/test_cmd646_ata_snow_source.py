"""Source/API guards for promoted CMD646 PowerPC ATA sources."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_ROOT = ROOT / "src/powerpc/drvAppleCMD646Root-104.2.2"
ACTIVE_CTL = ROOT / "src/powerpc/CMD646ATA-107.3.1"
DONOR_ROOT = ROOT / "src/releases/10.5.1/drvAppleCMD646Root-104.2.2"
ATA = ROOT / "src/powerpc/IOATAFamily-251.0.1"
PCI = ROOT / "src/powerpc/IOPCIFamily-144/IOKit/pci/IOPCIDevice.h"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
ROOT_TREE = "270875f3babaed99d15f944dbd508330f27fe69d"
CTL_TREE = "ab338ff32772b2ab8061700e0f59c56ca439a39b"
CTL_COMMIT = "044bc62b3ccca29bcdba9c6033450ceee4d251da"

def git_object(path):
    return subprocess.check_output(["git", "rev-parse", "HEAD:" + path], cwd=str(ROOT), universal_newlines=True).strip()

class CMD646PromotionTests(unittest.TestCase):
    def test_active_source_identities(self):
        self.assertEqual(git_object("src/powerpc/drvAppleCMD646Root-104.2.2"), ROOT_TREE)
        self.assertEqual(git_object("src/releases/10.5.1/drvAppleCMD646Root-104.2.2"), ROOT_TREE)
        self.assertEqual(git_object("src/powerpc/CMD646ATA-107.3.1"), CTL_TREE)
        self.assertEqual(git_object("historical/10.5/CMD646ATA/CMD646ATA-107.3.1"), CTL_COMMIT)

    def test_existing_projects_are_ppc_only(self):
        root_project = (ACTIVE_ROOT / "CMD646Root.pbproj/project.pbxproj").read_text(encoding="latin-1")
        ctl_project = (ACTIVE_CTL / "CMD646ATA.pbproj/project.pbxproj").read_text(encoding="latin-1")
        self.assertIn("VALID_ARCHS = ppc;", root_project)
        self.assertIn("VALID_ARCHS = ppc;", ctl_project)

    def test_controller_root_interface_matches_later_root(self):
        donor = (DONOR_ROOT / "CMD646Root.h").read_text(encoding="latin-1").splitlines()
        embedded = (ACTIVE_CTL / "CMD646Root.h").read_text(encoding="latin-1").splitlines()
        donor = [x for x in donor if "Copyright (c)" not in x]
        embedded = [x for x in embedded if "Copyright (c)" not in x]
        self.assertEqual(donor, embedded)
        ctl = (ACTIVE_CTL / "CMD646ATA.cpp").read_text(encoding="latin-1")
        self.assertIn("OSDynamicCast( CMD646Device, provider)", ctl)

    def test_snow_ioata_contract_covers_controller(self):
        ctl = (ACTIVE_CTL / "CMD646ATA.h").read_text(encoding="latin-1")
        ioata = (ATA / "IOATAController.h").read_text(encoding="latin-1")
        pciata = (ATA / "IOPCIATA.h").read_text(encoding="latin-1")
        self.assertIn("public IOPCIATA", ctl)
        for symbol in ("provideBusInfo", "selectConfig", "configureTFPointers", "handleDeviceInterrupt"):
            self.assertIn(symbol, ctl)
            self.assertTrue(symbol in ioata or symbol in pciata, symbol)

    def test_snow_pci_and_dbdma_headers_cover_includes(self):
        pci = PCI.read_text(encoding="latin-1")
        combined = (ACTIVE_ROOT / "CMD646Root.cpp").read_text(encoding="latin-1") + (ACTIVE_CTL / "CMD646ATA.cpp").read_text(encoding="latin-1")
        for symbol in ("configRead8", "configWrite8", "mapDeviceMemoryWithRegister", "setBusMasterEnable"):
            self.assertIn(symbol, pci)
            if symbol != "setBusMasterEnable":
                self.assertIn(symbol, combined)
        self.assertTrue((XNU / "iokit/IOKit/ppc/IODBDMA.h").is_file())
        self.assertIn("#include <IOKit/ppc/IODBDMA.h>", (ACTIVE_CTL / "CMD646ATA.h").read_text(encoding="latin-1"))

    def test_manifests_record_identity_preserving_promotion(self):
        for path, tree in (
            ("patches/drvAppleCMD646Root-104.2.2-snow-source.json", ROOT_TREE),
            ("patches/CMD646ATA-107.3.1-snow-source.json", CTL_TREE),
        ):
            manifest = json.loads((ROOT / path).read_text())
            self.assertEqual(manifest["source_tree_sha"], tree)
            self.assertEqual(manifest["recovered_source_tree_sha"], tree)
            self.assertEqual(manifest["mutation"], "none")

if __name__ == "__main__":
    unittest.main()
