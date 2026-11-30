"""Source-only contract for the Leopard AppleMediaBay donor."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MEDIABAY = ROOT / "src/releases/10.5.8/AppleMediaBay-102.3.1"


class AppleMediaBayDonorTests(unittest.TestCase):
    def test_exact_tree_identity(self):
        tree = subprocess.check_output(
            ["git", "rev-parse", "HEAD:src/releases/10.5.8/AppleMediaBay-102.3.1"],
            cwd=str(ROOT), universal_newlines=True,
        ).strip()
        self.assertEqual(tree, "adc63cb839c28807c76bc06e41515f0f42073d00")

    def test_keylargo_and_macio_platform_contract(self):
        source = (MEDIABAY / "AppleMediaBay.cpp").read_text(encoding="latin-1")
        header = (MEDIABAY / "AppleMediaBay.h").read_text(encoding="latin-1")

        self.assertIn('"keylargo-media-bay"', source)
        self.assertIn('serviceMatching("KeyLargo")', source)
        self.assertIn("AppleMacIO", source)
        self.assertIn("deviceATA", header)
        self.assertIn("AppleMediaBayATANub", header)

    def test_ata_nub_contract(self):
        source = (MEDIABAY / "AppleMediaBayATANub.cpp").read_text(
            encoding="latin-1"
        )
        header = (MEDIABAY / "AppleMediaBayATANub.h").read_text(
            encoding="latin-1"
        )
        project = (MEDIABAY / "AppleMediaBay.xcodeproj/project.pbxproj").read_text(
            encoding="latin-1"
        )

        self.assertIn("IOKit/ata/IOATATypes.h", source)
        self.assertIn("class AppleMediaBayATANub : public AppleMacIODevice", header)
        self.assertIn("media-bay", project)
        self.assertIn("AppleMacIODevice", project)


if __name__ == "__main__":
    unittest.main()
