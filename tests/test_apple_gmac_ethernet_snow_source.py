"""Contract for AppleGMACEthernet donor-to-working-source promotion."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/AppleGMACEthernet-159.3.1"
DONOR = ROOT / "src/releases/10.5.8/AppleGMACEthernet-159.3.1"
NETWORK = ROOT / "src/powerpc/IONetworkingFamily-65.2.1"
PCI = ROOT / "src/powerpc/IOPCIFamily-144"
MANIFEST = ROOT / "patches/AppleGMACEthernet-159.3.1-snow-source.json"

TREE = "0d6971c5cc48e9e4aee5c742e9f2c02ac9b3c500"
COMMIT = "216a3da0ee3c3ab4f55dec3d2bd9653598cc19fc"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT), universal_newlines=True,
    ).strip()


class AppleGMACEthernetSnowSourceTests(unittest.TestCase):
    def test_active_and_donor_trees_are_identical(self):
        self.assertEqual(git_object("src/powerpc/AppleGMACEthernet-159.3.1"), TREE)
        self.assertEqual(
            git_object("src/releases/10.5.8/AppleGMACEthernet-159.3.1"),
            TREE,
        )

    def test_retained_snow_network_and_pci_apis_cover_core_driver_contract(self):
        driver_h = (ACTIVE / "UniNEnet.h").read_text(encoding="latin-1")
        driver_cpp = (ACTIVE / "UniNEnet.cpp").read_text(encoding="latin-1")
        ethernet_h = (NETWORK / "IOEthernetController.h").read_text(encoding="latin-1")
        controller_h = (NETWORK / "IONetworkController.h").read_text(encoding="latin-1")
        cursor_h = (NETWORK / "IOMbufMemoryCursor.h").read_text(encoding="latin-1")
        pci_h = (PCI / "IOKit/pci/IOPCIDevice.h").read_text(encoding="latin-1")

        self.assertIn("class UniNEnet: public IOEthernetController", driver_h)
        self.assertIn("IOPCIDevice", driver_h)
        self.assertIn('serviceMatching( "KeyLargo" )', driver_cpp)

        for symbol in (
            "getHardwareAddress",
            "setPromiscuousMode",
            "setMulticastMode",
            "selectMedium",
            "getPacketFilters",
        ):
            self.assertTrue(symbol in ethernet_h or symbol in controller_h, symbol)

        self.assertIn("createOutputQueue", controller_h)
        self.assertIn("configureInterface", controller_h)
        self.assertIn("registerWithPolicyMaker", controller_h)
        self.assertIn("class IOMbufMemoryCursor", cursor_h)
        self.assertIn("class IOPCIDevice", pci_h)

    def test_manifest_records_zero_mutation_and_leopard_provenance(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], TREE)
        self.assertEqual(manifest["upstream_commit"], COMMIT)
        self.assertEqual(manifest["mutation"], "none")
        self.assertIn("Leopard donor", manifest["provenance"])


if __name__ == "__main__":
    unittest.main()
