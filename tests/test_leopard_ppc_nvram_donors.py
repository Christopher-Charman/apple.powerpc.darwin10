"""Source-only contract for Leopard PPC NVRAM donor sources."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "src/releases/10.5.8"
TREES = {
    "AppleCore99NVRAM-111.3.1": "82c89cd715a3dbf3c841d06d9be4fa50f73bc1e4",
    "AppleFlashNVRAM-105.4.0": "f702567c2520ae867df97e178dbbe544fc90bc7a",
}


class LeopardPPCNVRAMDonorTests(unittest.TestCase):
    def test_exact_tree_identities(self):
        for name, expected in sorted(TREES.items()):
            actual = subprocess.check_output(
                ["git", "rev-parse", "HEAD:src/releases/10.5.8/" + name],
                cwd=str(ROOT), universal_newlines=True,
            ).strip()
            self.assertEqual(actual, expected, name)

    def test_core99_nvram_controller_contract(self):
        header = (BASE / "AppleCore99NVRAM-111.3.1/Core99NVRAM.h").read_text(
            encoding="latin-1"
        )
        source = (BASE / "AppleCore99NVRAM-111.3.1/Core99NVRAM.cpp").read_text(
            encoding="latin-1"
        )

        self.assertIn("class Core99NVRAM : public IONVRAMController", header)
        self.assertIn("kCore99NVRAMAreaAOffset", header)
        self.assertIn("kCore99NVRAMAreaBOffset", header)
        self.assertIn("validateGeneration", source)
        self.assertIn("chrpCheckSum", source)
        self.assertIn("nvramShadow", source)

    def test_flash_nvram_controller_contract(self):
        header = (BASE / "AppleFlashNVRAM-105.4.0/AppleFlashNVRAM.h").read_text(
            encoding="latin-1"
        )
        source = (BASE / "AppleFlashNVRAM-105.4.0/AppleFlashNVRAM.cpp").read_text(
            encoding="latin-1"
        )

        self.assertIn("class AppleFlashNVRAM : public IONVRAMController", header)
        self.assertIn("class AppleFlashNVRAMMicronSharp", header)
        self.assertIn("class AppleFlashNVRAMAMD", header)
        self.assertIn("validateGeneration", source)
        self.assertIn("mNVRAMShadow", source)
        self.assertIn("kNVRAMSyncCommand", source)


if __name__ == "__main__":
    unittest.main()
