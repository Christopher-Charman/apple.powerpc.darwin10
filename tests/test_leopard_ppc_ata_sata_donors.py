"""Source-only contract for the Leopard PPC ATA/SATA donor layer."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "src/releases/10.5.8"
TREES = {
    "AppleK2SATA-104.3.2": "4e26e27091a0ebc97ec754a5215bb4a59014b290",
    "AppleK2SATARoot-105.2.2": "bd6f18082295edfd7ce13ece9a6c4af9c01409e8",
    "AppleKauaiATA-121.3.4": "77de893402fa465d39036a59b8fc79aaa629fb87",
    "KeyLargoATA-111.3.1": "0ee9fd8cfc0b3542bdb1cf73f65d410098eebbab",
    "AppleKiwiATA-102.3.2": "5c121d7eba9493f155e736d2659240c7e8c05899",
    "AppleKiwiRoot-105.3.1": "6ded1c6d0b6e892973642fed5eface7e8fd20679",
}


class LeopardPPCATASATADonorTests(unittest.TestCase):
    def test_exact_tree_identities(self):
        for name, expected in sorted(TREES.items()):
            actual = subprocess.check_output(
                ["git", "rev-parse", "HEAD:src/releases/10.5.8/" + name],
                cwd=str(ROOT), universal_newlines=True,
            ).strip()
            self.assertEqual(actual, expected, name)

    def test_k2_sata_root_controller_contract(self):
        sata = (BASE / "AppleK2SATA-104.3.2/AppleK2SATA.cpp").read_text(, encoding="latin-1")
        sata_project = (
            BASE / "AppleK2SATA-104.3.2/AppleK2SATA.pbproj/project.pbxproj"
        ).read_text()
        root = (BASE / "AppleK2SATARoot-105.2.2/AppleK2SATARoot.h").read_text()

        self.assertIn("IOPCIATA", sata)
        self.assertIn("com.apple.iokit.IOATAFamily", sata_project)
        self.assertIn("Local-Root", sata_project)
        self.assertIn("class AppleK2SATADevice", root)
        self.assertIn("class AppleK2SATAIC", root)

    def test_kiwi_root_controller_contract(self):
        ata_h = (BASE / "AppleKiwiATA-102.3.2/AppleKiwiATA.h").read_text()
        root_h = (BASE / "AppleKiwiRoot-105.3.1/AppleKiwiRoot.h").read_text()

        self.assertIn('#include "AppleKiwiRoot.h"', ata_h)
        self.assertIn("public IOPCIATA", ata_h)
        self.assertIn("class AppleKiwiDevice", root_h)
        self.assertIn("class AppleKiwiIC", root_h)

    def test_kauai_and_keylargo_use_ioata_contracts(self):
        kauai = (BASE / "AppleKauaiATA-121.3.4/AppleKauaiATA.h").read_text()
        keylargo = (BASE / "KeyLargoATA-111.3.1/KeyLargoATA.h").read_text()

        self.assertIn("MacIOATA", kauai)
        self.assertIn("MacIOATA", keylargo)
        self.assertIn("IOATADevConfig", kauai)
        self.assertIn("IOATADevConfig", keylargo)


if __name__ == "__main__":
    unittest.main()
