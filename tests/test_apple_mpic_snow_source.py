"""Contract for AppleMPIC donor-to-working-source promotion."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/AppleMPIC-1.5.3"
DONOR = ROOT / "src/releases/10.5.8/AppleMPIC-1.5.3"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
MANIFEST = ROOT / "patches/AppleMPIC-1.5.3-snow-source.json"

TREE = "370a2e9ce18a1cc30458ea1120166a42e65e79b6"
COMMIT = "2bb5e8d7c30f9a7bc078df493eaa99c992c06a38"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT), universal_newlines=True,
    ).strip()


class AppleMPICSnowSourceTests(unittest.TestCase):
    def test_active_and_donor_trees_are_identical(self):
        self.assertEqual(git_object("src/powerpc/AppleMPIC-1.5.3"), TREE)
        self.assertEqual(git_object("src/releases/10.5.8/AppleMPIC-1.5.3"), TREE)

    def test_snow_xnu_retains_interrupt_and_platform_contract(self):
        driver_h = (ACTIVE / "AppleMPIC.h").read_text(encoding="latin-1")
        project = (ACTIVE / "AppleMPIC.pbproj/project.pbxproj").read_text(encoding="latin-1")
        interrupt_h = (XNU / "iokit/IOKit/IOInterruptController.h").read_text(encoding="latin-1")
        platform_h = (XNU / "iokit/IOKit/IOPlatformExpert.h").read_text(encoding="latin-1")
        macio_h = (XNU / "iokit/IOKit/platform/AppleMacIODevice.h").read_text(encoding="latin-1")

        self.assertIn("class AppleMPICInterruptController : public IOInterruptController", driver_h)
        self.assertIn("virtual IOReturn getInterruptType", driver_h)
        self.assertIn("virtual IOReturn handleInterrupt", driver_h)
        self.assertIn("virtual IOReturn getInterruptType", interrupt_h)
        self.assertIn("virtual IOReturn handleInterrupt", interrupt_h)
        self.assertIn("registerInterruptController", platform_h)
        self.assertIn("setCPUInterruptProperties", platform_h)
        self.assertIn("class AppleMacIODevice", macio_h)
        self.assertIn("VALID_ARCHS = ppc;", project)
        self.assertIn('OTHER_CFLAGS = "-D_BIG_ENDIAN";', project)

    def test_manifest_records_zero_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], TREE)
        self.assertEqual(manifest["upstream_commit"], COMMIT)
        self.assertEqual(manifest["mutation"], "none")


if __name__ == "__main__":
    unittest.main()
