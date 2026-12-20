import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
AOA = ROOT / "src/powerpc/AppleOnboardAudio-258.3.1"
USB = ROOT / "src/powerpc/AppleUSBAudio-273.4.1"
MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-isub-optional-boundary.json"

class AppleISubOptionalBoundaryTests(unittest.TestCase):
    def test_interface_present_without_published_implementation(self):
        header = AOA / "AppleiSubEngine.h"
        self.assertTrue(header.is_file())
        self.assertIn("class AppleiSubEngine : public IOService", header.read_text(encoding="latin-1"))
        self.assertFalse(any(p.name == "AppleiSubEngine.cpp" for p in AOA.rglob("*")))
        self.assertFalse(any(p.name == "AppleiSubEngine.cpp" for p in USB.rglob("*")))

    def test_consumer_discovers_provider_dynamically(self):
        source = (AOA / "AppleLegacyAudio/AppleDBDMAAudio/Apple02DBDMAAudioDMAEngine.cpp").read_text(encoding="latin-1")
        self.assertIn('serviceMatching ("AppleiSubEngine")', source)
        self.assertIn("gIOPublishNotification", source)
        self.assertIn("if (NULL != iSubEngine)", source)
        self.assertIn("iSubEngine->StopiSub", source)

    def test_manifest_classifies_optional_boundary(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertFalse(data["base_system_source_dependency"])
        self.assertIn("optional unavailable", data["classification"])
        self.assertIn("source-graph classification only", data["validation_boundary"])

if __name__ == "__main__":
    unittest.main()
