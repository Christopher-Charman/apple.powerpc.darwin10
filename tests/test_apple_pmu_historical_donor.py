"""Regression guard for historical ApplePMU donor recovery."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DONOR = ROOT / "historical/donors/ApplePMU-xnu-1.1"
EXPECTED_TREE = "619c1f92af4569fc37150a963e9fda7ec7aee058"


class ApplePMUHistoricalDonorTests(unittest.TestCase):
    def test_scoped_donor_tree_identity(self):
        tree = subprocess.check_output(
            ["git", "rev-parse", "HEAD:historical/donors/ApplePMU-xnu-1.1"],
            cwd=str(ROOT), universal_newlines=True,
        ).strip()
        self.assertEqual(tree, EXPECTED_TREE)

    def test_apple_service_and_command_transport_are_present(self):
        source = (DONOR / "pmu.cpp").read_text(encoding="latin-1")
        self.assertIn("OSDefineMetaClassAndStructors(ApplePMU,IOService)", source)
        self.assertIn("ApplePMU::sendMiscCommand", source)
        self.assertIn("ApplePMU::registerForADBInterrupts", source)

    def test_manifest_pins_later_interface_evidence(self):
        manifest = json.loads((DONOR / "SOURCE.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_identity"]["source_commit"], "1fa6ce3b7e7926a8dbb73ea754e891b346407f04")
        evidence = manifest["interface_reconstruction_evidence"]
        self.assertEqual(evidence["commit"], "1803de6542e90ac878fd99aa808b15449a124fb4")
        self.assertEqual(
            set(evidence["observed_contract"]),
            {"sendMiscCommand", "registerForPMUInterrupts", "deRegisterClient", "callPlatformFunction"},
        )

    def test_no_active_snow_provider_is_promoted(self):
        self.assertFalse((ROOT / "src/powerpc/ApplePMU").exists())
        self.assertFalse((ROOT / "src/powerpc/ApplePMU-1.1").exists())


if __name__ == "__main__":
    unittest.main()
