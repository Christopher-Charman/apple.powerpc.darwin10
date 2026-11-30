"""Source-only contract for Leopard PowerPC serial donor sources."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "src/releases/10.5.8"
TREES = {
    "AppleRS232Serial-130.2.7": "b0d39eefbc7332f0ab42d69f692290f6b1971bbd",
    "AppleSCCSerial-132.4.2": "44bcfc7a47cbbdfcf545fa1279ca5bc9a20f795d",
}


class LeopardPPCSerialDonorTests(unittest.TestCase):
    def test_exact_tree_identities(self):
        for name, expected in sorted(TREES.items()):
            actual = subprocess.check_output(
                ["git", "rev-parse", "HEAD:src/releases/10.5.8/" + name],
                cwd=str(ROOT), universal_newlines=True,
            ).strip()
            self.assertEqual(actual, expected, name)

    def test_rs232_uses_ioserial_macio_and_dbdma(self):
        root = BASE / "AppleRS232Serial-130.2.7"
        header = (root / "AppleRS232Serial.h").read_text(encoding="latin-1")
        source = (root / "AppleRS232Serial.cpp").read_text(encoding="latin-1")
        project = (root / "AppleRS232Serial.xcode/project.pbxproj").read_text(
            encoding="latin-1"
        )

        self.assertIn("class AppleRS232Serial : public IOSerialDriverSync", header)
        self.assertIn("IOKit/ppc/IODBDMA.h", header)
        self.assertIn("OSDynamicCast(AppleMacIODevice, provider)", source)
        self.assertIn("IOSerialFamily.kext/Contents/PlugIns", project)
        self.assertIn("com.apple.iokit.IOSerialFamily", project)

    def test_scc_uses_ppc_macio_dbdma_path(self):
        root = BASE / "AppleSCCSerial-132.4.2"
        header = (root / "PPCSerialPort.h").read_text(encoding="latin-1")
        source = (root / "PPCSerialPort.cpp").read_text(encoding="latin-1")
        project = (root / "AppleSCCSerial.xcode/project.pbxproj").read_text(
            encoding="latin-1"
        )

        self.assertIn("MacOSX IOKit ppc", header)
        self.assertIn("class AppleSCCSerial : public IOSerialDriverSync", header)
        self.assertIn("IOKit/ppc/IODBDMA.h", header)
        self.assertIn("OSDynamicCast(AppleMacIODevice, provider)", source)
        self.assertIn("IORS232SerialStreamSync", source)
        self.assertIn("IOSerialFamily.kext/Contents/PlugIns", project)
        self.assertIn("com.apple.iokit.IOSerialFamily", project)


if __name__ == "__main__":
    unittest.main()
