"""Source-only contract for the Leopard PPC platform-foundation donor layer."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "src/releases/10.5.8"
TREES = {
    "AppleMacRISC2PE-187.0.5": "3f27ade4fda1d317cd8e38fd9ac78594a6d89cb8",
    "AppleMacRISC4PE-204.0.9": "83eef0342bb954fd7d8f999ea796f3e776586272",
    "AppleMacRiscPCI-3.4": "66b304681d00e10789b6df51e97ce9d548144236",
    "AppleKeyLargo-172.3.1": "68d7bb218f901a84316ca96561a2a1b11e6a6732",
    "AppleMPIC-1.5.3": "370a2e9ce18a1cc30458ea1120166a42e65e79b6",
    "AppleVIA-151.0.1": "606d2da2eb6b9d61e64a7b474c374ca3effba682",
}


class LeopardPPCPlatformDonorTests(unittest.TestCase):
    def test_exact_tree_identities(self):
        for name, expected in sorted(TREES.items()):
            actual = subprocess.check_output(
                ["git", "rev-parse", "HEAD:src/releases/10.5.8/" + name],
                cwd=str(ROOT),
                universal_newlines=True,
            ).strip()
            self.assertEqual(actual, expected, name)

    def test_macrisc2_dependency_edges_are_in_source(self):
        base = BASE / "AppleMacRISC2PE-187.0.5"
        cpu = (base / "MacRISC2CPU.cpp").read_text()
        power = (base / "MacRISC2PowerTree.cpp").read_text()
        platform = (base / "MacRISC2.cpp").read_text()

        self.assertIn('serviceMatching("KeyLargo")', cpu)
        self.assertIn('serviceMatching("AppleMPICInterruptController")', cpu)
        self.assertIn("IOPCIBridge", platform)
        self.assertIn("KeyLargo", power)
        self.assertIn("USBKeyLargo", power)

    def test_macrisc4_dependency_edges_are_in_source(self):
        base = BASE / "AppleMacRISC4PE-204.0.9"
        cpu = (base / "MacRISC4CPU.cpp").read_text()
        pe = (base / "MacRISC4PE.cpp").read_text()

        self.assertIn('serviceMatching("KeyLargo")', cpu)
        self.assertIn("AppleMPIC", pe)
        self.assertIn("u3", pe)
        self.assertIn("K2", pe)

    def test_companion_platform_sources_are_present(self):
        self.assertTrue((BASE / "AppleMacRiscPCI-3.4/AppleMacRiscPCI.cpp").is_file())
        self.assertTrue((BASE / "AppleKeyLargo-172.3.1/AppleKeyLargo.cpp").is_file())
        self.assertTrue((BASE / "AppleKeyLargo-172.3.1/AppleK2.cpp").is_file())
        self.assertTrue((BASE / "AppleMPIC-1.5.3/AppleMPIC.cpp").is_file())
        self.assertTrue((BASE / "AppleVIA-151.0.1/AppleVIA.cpp").is_file())


if __name__ == "__main__":
    unittest.main()
