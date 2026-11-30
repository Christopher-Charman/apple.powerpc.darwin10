"""Source-only contract for the Leopard CMD646 ATA donor layer."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE_BASE = ROOT / "src/releases/10.5.1"\nHISTORICAL_BASE = ROOT / "historical/10.5/CMD646ATA"
TREES = {
    "src/releases/10.5.1/drvAppleCMD646Root-104.2.2": "270875f3babaed99d15f944dbd508330f27fe69d",
    "historical/10.5/CMD646ATA/CMD646ATA-107.3.1": "ab338ff32772b2ab8061700e0f59c56ca439a39b",
}


class LeopardCMD646ATADonorTests(unittest.TestCase):
    def test_exact_tree_identities(self):
        for name, expected in sorted(TREES.items()):
            actual = subprocess.check_output(
                ["git", "rev-parse", "HEAD:" + name],
                cwd=str(ROOT), universal_newlines=True,
            ).strip()
            self.assertEqual(actual, expected, name)

    def test_root_publishes_cmd646_device_nubs(self):
        root = RELEASE_BASE / "drvAppleCMD646Root-104.2.2"
        header = (root / "CMD646Root.h").read_text(encoding="latin-1")
        source = (root / "CMD646Root.cpp").read_text(encoding="latin-1")
        project = (root / "CMD646Root.pbproj/project.pbxproj").read_text(
            encoding="latin-1"
        )

        self.assertIn("class CMD646Root : public IOService", header)
        self.assertIn("class CMD646Device : public IOService", header)
        self.assertIn("nub = new CMD646Device", source)
        self.assertIn("IOPCIDevice", source)
        self.assertIn("CMD646Root.kext", project)

    def test_controller_consumes_root_and_ioata(self):
        root = HISTORICAL_BASE / "CMD646ATA-107.3.1"
        source = (root / "CMD646ATA.cpp").read_text(encoding="latin-1")
        header = (root / "CMD646ATA.h").read_text(encoding="latin-1")
        project = (root / "CMD646ATA.pbproj/project.pbxproj").read_text(
            encoding="latin-1"
        )

        self.assertIn('#include "CMD646Root.h"', source)
        self.assertIn("class CMD646ATA : public IOPCIATA", header)
        self.assertIn("CMD646Device", project)
        self.assertIn("com.apple.driver.CMD646Root", project)
        self.assertIn("com.apple.iokit.IOATAFamily", project)


if __name__ == "__main__":
    unittest.main()
