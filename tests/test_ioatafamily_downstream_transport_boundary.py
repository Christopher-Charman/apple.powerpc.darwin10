"""Source/dependency guard for IOATAFamily -> IOATAPIProtocolTransport."""
import json
import pathlib
import plistlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
ATA = ROOT / "src/powerpc/IOATAFamily-251.0.1"
ATAPI = ROOT / "src/powerpc/IOATAPIProtocolTransport-251.0.1"
MANIFEST = ROOT / "patches/IOATAFamily-251.0.1-downstream-transport-boundary.json"
GATE = ROOT / "tools/native-ioatafamily-251.0.1-downstream-ppc-build.sh"
DOWNSTREAM_GATE = ROOT / "tools/native-ioatapi-251.0.1-ppc-build.sh"

class IOATAFamilyDownstreamTransportBoundaryTests(unittest.TestCase):
    def test_ioatafamily_producer_is_represented(self):
        info = plistlib.loads((ATA / "Info-IOATAFamily.plist").read_bytes())
        self.assertEqual(info["CFBundleIdentifier"], "com.apple.iokit.IOATAFamily")
        self.assertEqual(info["CFBundleVersion"], "2.5.1")
        self.assertTrue((ATA / "IOATADevice.h").is_file())
        self.assertTrue((ATA / "IOATADevice.cpp").is_file())
        self.assertTrue((ROOT / "src/powerpc/xnu-1504.15.3").is_dir())
        for kpi in ("com.apple.kpi.bsd","com.apple.kpi.iokit","com.apple.kpi.libkern","com.apple.kpi.mach"):
            self.assertEqual(info["OSBundleLibraries"][kpi], "8.0.0")

    def test_downstream_transport_matches_ioata_device(self):
        info = plistlib.loads((ATAPI / "Info-IOATAPIProtocolTransport.plist").read_bytes())
        personality = info["IOKitPersonalities"]["IOATAPIProtocolTransport"]
        self.assertEqual(personality["IOProviderClass"], "IOATADevice")
        self.assertEqual(info["OSBundleLibraries"]["com.apple.iokit.IOATAFamily"], "1.4.8f1")
        self.assertEqual(info["CFBundleVersion"], "2.5.1")

    def test_manifest_preserves_closed_ioscsi_boundary(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertFalse(data["source_mutation"])
        self.assertEqual(data["producer"]["version"], "2.5.1")
        self.assertEqual(data["downstream_transport"]["ioatafamily_minimum"], "1.4.8f1")
        self.assertIn("closed Snow SDK/runtime", data["downstream_transport"]["ioscsi_boundary"])

    def test_native_gate_builds_family_then_existing_transport_gate(self):
        gate = GATE.read_text(encoding="utf-8")
        self.assertIn('target="IOATAFamily"', gate)
        self.assertIn("native-ioatapi-251.0.1-ppc-build.sh", gate)
        self.assertIn("kext_load=not_performed", gate)
        self.assertTrue(DOWNSTREAM_GATE.is_file())

if __name__ == "__main__":
    unittest.main()
