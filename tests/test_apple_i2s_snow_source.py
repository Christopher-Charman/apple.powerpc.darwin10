"""Contract for AppleI2S donor-to-working-source promotion."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/AppleI2S-101.3.1"
DONOR = ROOT / "src/releases/10.5.8/AppleI2S-101.3.1"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
MANIFEST = ROOT / "patches/AppleI2S-101.3.1-snow-source.json"

TREE = "3cb032ae988ea423494ccb629b17bc710ead7fab"
COMMIT = "83ef7c9e83f99508661ccc40ebd89304b48f9e19"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT), universal_newlines=True,
    ).strip()


class AppleI2SSnowSourceTests(unittest.TestCase):
    def test_active_and_donor_trees_are_identical(self):
        self.assertEqual(git_object("src/powerpc/AppleI2S-101.3.1"), TREE)
        self.assertEqual(git_object("src/releases/10.5.8/AppleI2S-101.3.1"), TREE)

    def test_snow_xnu_retains_provider_and_platform_function_contract(self):
        source = (ACTIVE / "AppleI2S.cpp").read_text(encoding="latin-1")
        header = (ACTIVE / "AppleI2S.h").read_text(encoding="latin-1")
        project = (ACTIVE / "AppleI2S.xcodeproj/project.pbxproj").read_text(encoding="latin-1")
        ioservice = (XNU / "iokit/IOKit/IOService.h").read_text(encoding="latin-1")
        macio = (XNU / "iokit/IOKit/platform/AppleMacIODevice.h").read_text(encoding="latin-1")
        exports = (XNU / "config/IOKit.ppc.exports").read_text(encoding="latin-1")

        self.assertIn("class AppleI2S : public IOService", header)
        self.assertIn('IONameMatch', project)
        self.assertIn('<string>i2s</string>', project)
        self.assertIn('<string>AppleMacIODevice</string>', project)
        self.assertIn("callPlatformFunction( const OSSymbol *", ioservice)
        self.assertIn("callPlatformFunction( const char *", ioservice)
        self.assertIn("class AppleMacIODevice", macio)
        self.assertIn("AppleMacIODevice", exports)
        self.assertIn('callPlatformFunction("mac-io-publishChildren"', source)

    def test_manifest_records_zero_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], TREE)
        self.assertEqual(manifest["upstream_commit"], COMMIT)
        self.assertEqual(manifest["mutation"], "none")


if __name__ == "__main__":
    unittest.main()
