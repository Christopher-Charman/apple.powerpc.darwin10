"""Source-only contract for the Leopard PCCard ATA donor layer."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "src/releases/10.5.8"
TREES = {
    "IOPCCardFamily-48": "01c7f3bab1a4e9e34c44b4cfcbd645c8857e6c0e",
    "ApplePCCardATA-103.3.2": "4295d2b9b086ee979a29cbb0a87322ec18f390c8",
    "ApplePCCard16ATA-113": "25becbed83abf4a70c1e9fe734610e8ef755a6a2",
}


class LeopardPCCardATADonorTests(unittest.TestCase):
    def test_exact_tree_identities(self):
        for name, expected in sorted(TREES.items()):
            actual = subprocess.check_output(
                ["git", "rev-parse", "HEAD:src/releases/10.5.8/" + name],
                cwd=str(ROOT),
                universal_newlines=True,
            ).strip()
            self.assertEqual(actual, expected, name)

    def test_iopccard_family_exposes_powerpc_16bit_nub(self):
        root = BASE / "IOPCCardFamily-48"
        device = (root / "pccard/IOPCCard16Device.h").read_text(
            encoding="latin-1"
        )
        enabler = (root / "pccard/IOPCCard16Enabler.h").read_text(
            encoding="latin-1"
        )

        self.assertIn("class IOPCCard16Device : public IOService", device)
        self.assertIn("eieio instruction is included on PPC", device)
        self.assertIn("class IOPCCard16Enabler : public OSObject", enabler)
        self.assertIn("IOPCCard16Device *", enabler)

    def test_16bit_ata_bridge_consumes_iopccard_family(self):
        root = BASE / "ApplePCCard16ATA-113"
        source = (root / "ApplePCCard16ATA.cpp").read_text(encoding="latin-1")
        header = (root / "ApplePCCard16ATA.h").read_text(encoding="latin-1")
        project = (root / "ApplePCCard16ATA.pbproj/project.pbxproj").read_text(
            encoding="latin-1"
        )

        self.assertIn("IOPCCard16Device", source)
        self.assertIn(
            "class ApplePCCard16ATAEnabler : public IOPCCard16Enabler",
            header,
        )
        self.assertIn('"pccard-ata"', header)
        self.assertIn("com.apple.iokit.IOPCCardFamily", project)

    def test_pccard_ata_consumes_bridge_and_ioata(self):
        root = BASE / "ApplePCCardATA-103.3.2"
        header = (root / "ApplePCCardATA.h").read_text(encoding="latin-1")
        project = (root / "ApplePCCardATA.pbproj/project.pbxproj").read_text(
            encoding="latin-1"
        )

        self.assertIn("class ApplePCCardATA : public IOATAController", header)
        self.assertIn("ApplePCCard16ATA", project)
        self.assertIn("com.apple.iokit.IOATAFamily", project)


if __name__ == "__main__":
    unittest.main()
