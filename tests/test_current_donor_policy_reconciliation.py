"""Guard against superseded donor-only classifications in current source policy."""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
POLICY = ROOT / "docs/DARWIN_9_10_SOURCE_POLICY.md"

class SupersededDonorPolicyTests(unittest.TestCase):
    def test_current_policy_does_not_reopen_accepted_working_sources(self):
        text = POLICY.read_text(encoding="utf-8")
        stale = (
            "These remain donor sources, not accepted Snow Leopard KEXTs.",
            "These remain donor sources, not accepted Snow Leopard networking KEXTs.",
            "These remain donor sources, not accepted Snow Leopard serial KEXTs.",
            "It remains donor source, not an accepted Snow Leopard KEXT.",
            "These remain donor sources, not accepted Snow Leopard NVRAM KEXTs.",
            "These are donor sources, not accepted Snow Leopard drivers or services.",
            "These are donor sources, not accepted Snow Leopard KEXTs.",
        )
        for phrase in stale:
            self.assertNotIn(phrase, text)

    def test_policy_points_to_current_acceptance_records(self):
        text = POLICY.read_text(encoding="utf-8")
        required = (
            "docs/provenance/CMD646-ATA-snow-source.md",
            "docs/provenance/legacy-pci-ethernet-snow-source.md",
            "docs/provenance/PowerPC-serial-snow-source.md",
            "docs/provenance/AppleMediaBay-102.3.1-snow-source.md",
            "docs/provenance/PowerPC-NVRAM-snow-source.md",
            "docs/provenance/AppleThermal-101.3.2-snow-source.md",
            "docs/provenance/AppleFan-110.3.1-snow-source.md",
            "docs/provenance/AppleGPIO-131.0.0-core-snow-source.md",
            "docs/provenance/DynamicPowerStep-1.6.0-snow-source.md",
            "docs/provenance/K2-SATA-snow-source.md",
            "docs/provenance/Builtin-Parallel-ATA-snow-source.md",
            "docs/provenance/Kiwi-ATA-snow-source.md",
        )
        for path in required:
            self.assertIn(path, text, path)
            self.assertTrue((ROOT / path).is_file(), path)

if __name__ == "__main__":
    unittest.main()
