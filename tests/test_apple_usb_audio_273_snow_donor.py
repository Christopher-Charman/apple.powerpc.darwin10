"""Regression contract for AppleUSBAudio-273.4.1 Snow donor promotion."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/AppleUSBAudio-273.4.1"
DONOR = ROOT / "historical/donors/AppleUSBAudio-273.4.1"
MANIFEST = ROOT / "patches/AppleUSBAudio-273.4.1-snow-donor.json"
GATE = ROOT / "tools/native-appleusbaudio-273-ppc-build.sh"
TREE = "190af8ba12e60d5a9422ee90429ab4dccd707849"
COMMIT = "62fcb03e2c2ea5c5335b4b488d897d8f7a5ca020"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT), universal_newlines=True,
    ).strip()


class AppleUSBAudio273SnowDonorTests(unittest.TestCase):
    def test_active_and_immutable_donor_are_exact_pinned_tree(self):
        self.assertEqual(git_object("src/powerpc/AppleUSBAudio-273.4.1"), TREE)
        self.assertEqual(git_object("historical/donors/AppleUSBAudio-273.4.1"), TREE)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_commit"], COMMIT)
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["immutable_donor_tree_sha"], TREE)
        self.assertEqual(manifest["file_count"], 20)
        for relpath, expected in manifest["blobs"].items():
            self.assertEqual(git_object("src/powerpc/AppleUSBAudio-273.4.1/" + relpath), expected, relpath)
            self.assertEqual(git_object("historical/donors/AppleUSBAudio-273.4.1/" + relpath), expected, relpath)

    def test_darwinbuild_inherits_273_4_1_through_10_6_8(self):
        f569 = (ROOT / "tooling/darwinbuild/plists/10F569.plist").read_text(encoding="utf-8")
        h574 = (ROOT / "tooling/darwinbuild/plists/10H574.plist").read_text(encoding="utf-8")
        j567 = (ROOT / "tooling/darwinbuild/plists/10J567.plist").read_text(encoding="utf-8")
        j869 = (ROOT / "tooling/darwinbuild/plists/10J869.plist").read_text(encoding="utf-8")
        k540 = (ROOT / "tooling/darwinbuild/plists/10K540.plist").read_text(encoding="utf-8")
        self.assertIn("AppleUSBAudio", f569)
        self.assertIn("273.4.1", f569)
        self.assertRegex(h574, r"<key>inherits</key>\\s*<string>10F569</string>")
        self.assertNotIn("AppleUSBAudio", h574)
        self.assertRegex(j567, r"<key>inherits</key>\\s*<string>10H574</string>")
        self.assertNotIn("AppleUSBAudio", j567)
        self.assertRegex(j869, r"<key>inherits</key>\\s*<string>10J567</string>")
        self.assertNotIn("AppleUSBAudio", j869)
        self.assertRegex(k540, r"<key>inherits</key>\\s*<string>10J869</string>")
        self.assertIn("<string>Mac OS X 10.6.8</string>", k540)
        self.assertNotIn("AppleUSBAudio", k540)
        release = (ROOT / "source-releases/10.6.8.json").read_text(encoding="utf-8")
        self.assertNotIn('"AppleUSBAudio"', release)

    def test_project_is_source_complete_and_powerpc_eligible(self):
        project = (ACTIVE / "AppleUSBAudio.xcodeproj/project.pbxproj").read_text(encoding="latin-1")
        props = (ACTIVE / "AppleUSBAudioProjectProperties.h").read_text(encoding="latin-1")
        info = (ACTIVE / "Info.plist").read_text(encoding="latin-1")
        self.assertIn('name = "AppleUSBAudio (Kernel Extension)"', project)
        self.assertIn("name = AppleUSBAudioFloatLib", project)
        self.assertGreaterEqual(project.count("\n\t\t\t\t\tppc,"), 12)
        for source in (
            "AppleUSBAudioDevice.cpp",
            "AppleUSBAudioEngine.cpp",
            "AppleUSBAudioPlugin.cpp",
            "AppleUSBAudioDictionary.cpp",
            "AppleUSBAudioStream.cpp",
            "BigNum.cpp",
            "AppleUSBAudioClip.cpp",
        ):
            self.assertIn(source + " in Sources", project)
        self.assertIn("<string>2.7.3f1</string>", props)
        self.assertIn("<string>com.apple.driver.AppleUSBAudio</string>", info)
        self.assertIn("<key>com.apple.iokit.IOAudioFamily</key>", info)
        self.assertIn("<key>com.apple.iokit.IOUSBFamily</key>", info)
        self.assertTrue((ROOT / "src/powerpc/IOAudioFamily-183.4.2").is_dir())
        self.assertTrue((ROOT / "src/powerpc/IOUSBFamily-424.4.1").is_dir())

    def test_optional_isub_provider_is_not_fabricated(self):
        combined = "\n".join(
            path.read_text(encoding="latin-1")
            for path in ACTIVE.rglob("*")
            if path.is_file() and path.suffix in {".cpp", ".h", ".plist"}
        )
        self.assertNotIn("AppleiSubEngine", combined)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertIn("separate boundary", manifest["optional_boundary"]["AppleiSubEngine"])

    def test_native_gate_is_compile_link_only(self):
        gate = GATE.read_text(encoding="utf-8")
        for token in (
            "NATIVE_APPLEUSBAUDIO_273_PPC_BUILD",
            'AppleUSBAudio (Kernel Extension)',
            "ARCHS=ppc",
            "VALID_ARCHS=ppc",
            "AppleUSBAudioFloatLib",
            "NATIVE_APPLEUSBAUDIO_273_PPC_BUILD_PASS",
        ):
            self.assertIn(token, gate)
        for forbidden in ("kextload", "kextutil", "kmutil", "ioreg", "system_profiler"):
            self.assertNotIn(forbidden, gate)


if __name__ == "__main__":
    unittest.main()
