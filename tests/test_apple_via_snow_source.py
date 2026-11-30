"""Contract for AppleVIA donor-to-working-source promotion."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/AppleVIA-151.0.1"
DONOR = ROOT / "src/releases/10.5.8/AppleVIA-151.0.1"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
MANIFEST = ROOT / "patches/AppleVIA-151.0.1-snow-source.json"
TREE = "606d2da2eb6b9d61e64a7b474c374ca3effba682"
COMMIT = "3f60d1b889a22b3facf623975b5eab22bc2f3139"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT), universal_newlines=True,
    ).strip()


class AppleVIASnowSourceTests(unittest.TestCase):
    def test_active_and_donor_trees_are_identical(self):
        self.assertEqual(git_object("src/powerpc/AppleVIA-151.0.1"), TREE)
        self.assertEqual(git_object("src/releases/10.5.8/AppleVIA-151.0.1"), TREE)

    def test_existing_ppc_and_matching_contract(self):
        project = (ACTIVE / "AppleVIA.pbproj/project.pbxproj").read_text(encoding="latin-1")
        self.assertIn("VALID_ARCHS = ppc;", project)
        self.assertIn('OTHER_CFLAGS = "-D_BIG_ENDIAN";', project)
        self.assertIn("<string>via-pmu</string>", project)
        self.assertIn("<string>via-cuda</string>", project)
        self.assertIn("<string>AppleMacIODevice</string>", project)

    def test_snow_xnu_retains_core_driver_contract(self):
        source = (ACTIVE / "AppleVIA.cpp").read_text(encoding="latin-1")
        header = (ACTIVE / "AppleVIA.h").read_text(encoding="latin-1")
        service_h = (XNU / "iokit/IOKit/IOService.h").read_text(encoding="latin-1")
        interrupt_h = (XNU / "iokit/IOKit/IOInterruptController.h").read_text(encoding="latin-1")
        macio_h = (XNU / "iokit/IOKit/platform/AppleMacIODevice.h").read_text(encoding="latin-1")

        self.assertIn("class AppleVIA : public IOService", header)
        self.assertIn("class AppleVIAInterruptController : public IOInterruptController", header)
        self.assertIn("class AppleMacIODevice", macio_h)
        for symbol in ("mapDeviceMemoryWithIndex", "registerInterrupt", "enableInterrupt", "callPlatformFunction"):
            self.assertIn(symbol, service_h)
        for symbol in ("getInterruptHandlerAddress", "handleInterrupt", "disableVectorHard", "enableVector", "causeVector"):
            self.assertIn(symbol, interrupt_h)
        self.assertIn("mac-io-publishChildren", source)
        self.assertIn("GetDefaultBusSpeeds", source)

    def test_manifest_records_zero_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["upstream_commit"], COMMIT)
        self.assertEqual(manifest["mutation"], "none")


if __name__ == "__main__":
    unittest.main()
