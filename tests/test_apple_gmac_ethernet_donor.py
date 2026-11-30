"""Source-only contract for the Leopard AppleGMACEthernet donor."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GMAC = ROOT / "src/releases/10.5.8/AppleGMACEthernet-159.3.1"


class AppleGMACEthernetDonorTests(unittest.TestCase):
    def test_exact_tree_identity(self):
        tree = subprocess.check_output(
            ["git", "rev-parse", "HEAD:src/releases/10.5.8/AppleGMACEthernet-159.3.1"],
            cwd=str(ROOT), universal_newlines=True,
        ).strip()
        self.assertEqual(tree, "0d6971c5cc48e9e4aee5c742e9f2c02ac9b3c500")

    def test_networking_and_platform_dependencies(self):
        project = (GMAC / "AppleGMACEthernet.xcodeproj/project.pbxproj").read_text(encoding="latin-1")
        source = (GMAC / "UniNEnet.cpp").read_text(encoding="latin-1")
        header = (GMAC / "UniNEnet.h").read_text(encoding="latin-1")

        self.assertIn("IONetworkingFamily.kext/Contents/PlugIns", project)
        self.assertIn("com.apple.iokit.IONetworkingFamily", project)
        self.assertIn("com.apple.iokit.IOPCIFamily", project)
        self.assertIn('matchEntry->isEqualTo( "K2-GMAC" )', source)
        self.assertIn('serviceMatching( "KeyLargo" )', source)
        self.assertIn("IOPCIDevice", source)
        self.assertIn("IOEthernetController", header)

    def test_phy_and_power_paths_exist(self):
        mii = (GMAC / "UniNEnetMII.cpp").read_text(encoding="latin-1")
        power = (GMAC / "UniNPowerSaver.cpp").read_text(encoding="latin-1")

        self.assertIn("miiReadWord", mii)
        self.assertIn("miiWriteWord", mii)
        self.assertIn("kWOLWakeupCSR_Magic_Wakeup_Enable", power)
        self.assertIn("powerStateForDomainState", power)


if __name__ == "__main__":
    unittest.main()
