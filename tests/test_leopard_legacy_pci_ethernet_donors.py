"""Source-only contract for Leopard legacy PCI Ethernet donors."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "src/releases/10.5.8"
TREES = {
    "Apple3Com3C90x-10": "23c37c8869b191fee82ddef3c55bbc66493464d6",
    "AppleIntel8255x-19": "3a9df3846d0a85a01f94c8998e78278f0c8c5135",
}


class LeopardLegacyPCIEthernetDonorTests(unittest.TestCase):
    def test_exact_tree_identities(self):
        for name, expected in sorted(TREES.items()):
            actual = subprocess.check_output(
                ["git", "rev-parse", "HEAD:src/releases/10.5.8/" + name],
                cwd=str(ROOT), universal_newlines=True,
            ).strip()
            self.assertEqual(actual, expected, name)

    def test_3com_is_pci_ionetworking_driver(self):
        root = BASE / "Apple3Com3C90x-10"
        header = (root / "3C90x.h").read_text(encoding="latin-1")
        source = (root / "3C90x.cpp").read_text(encoding="latin-1")
        project = (root / "Apple3Com3C90x.pbproj/project.pbxproj").read_text(
            encoding="latin-1"
        )

        self.assertIn("class Apple3Com3C90x : public IOEthernetController", header)
        self.assertIn("IOPCIDevice", header)
        self.assertIn("OSDynamicCast( IOPCIDevice, provider )", source)
        self.assertIn("IONetworkingFamily.kext/Contents/PlugIns", project)
        self.assertIn("com.apple.iokit.IONetworkingFamily", project)
        self.assertIn("com.apple.iokit.IOPCIFamily", project)

    def test_intel_8255x_is_pci_ionetworking_driver(self):
        root = BASE / "AppleIntel8255x-19"
        header = (root / "i82557.h").read_text(encoding="latin-1")
        source = (root / "i82557.cpp").read_text(encoding="latin-1")
        project = (root / "AppleIntel8255x.xcodeproj/project.pbxproj").read_text(
            encoding="latin-1"
        )
        info = (root / "Info-AppleIntel8255x.plist").read_text(
            encoding="latin-1"
        )

        self.assertIn("class Intel82557 : public IOEthernetController", header)
        self.assertIn("IOPCIDevice", header)
        self.assertIn("OSDynamicCast(IOPCIDevice, provider)", source)
        self.assertIn("com.apple.iokit.IONetworkingFamily", info)
        self.assertIn("com.apple.iokit.IOPCIFamily", info)
        self.assertIn("AppleIntel8255x.kext", project)


if __name__ == "__main__":
    unittest.main()
