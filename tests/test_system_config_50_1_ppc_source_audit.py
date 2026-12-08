"""Static PowerPC source-boundary audit for system_config-50.1."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "src/powerpc/system_config-50.1"
RR = ROOT / "src/releases/10.6.8/system_config-50.1"
TREE = "9b068e8ea7be5f10e6afb0b9e6350f5612312206"
MANIFEST = ROOT / "patches/system_config-50.1-ppc-source-audit.json"

LINEAGE = {
    "10.5.1": "system_config-49",
    "10.5.2": "system_config-49",
    "10.5.3": "system_config-49",
    "10.5.4": "system_config-49",
    "10.5.5": "system_config-49",
    "10.5.6": "system_config-49",
    "10.5.7": "system_config-49",
    "10.5.8": "system_config-49",
    "10.6": "system_config-49",
    "10.6.1": "system_config-49",
    "10.6.2": "system_config-49",
    "10.6.3": "system_config-50.1",
    "10.6.4": "system_config-50.1",
    "10.6.5": "system_config-50.1",
    "10.6.6": "system_config-50.1",
    "10.6.7": "system_config-50.1",
    "10.6.8": "system_config-50.1",
}

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "system_config"]
    if len(matches) != 1:
        raise AssertionError("expected one system_config entry in " + version)
    return matches[0]["tag"]

class SystemConfig501PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/system_config-50.1"), TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/system_config-50.1"), TREE)
        self.assertEqual(
            g("diff", "--name-only", "HEAD:src/releases/10.6.8/system_config-50.1",
              "HEAD:src/powerpc/system_config-50.1"),
            "",
        )

    def test_release_lineage(self):
        for version, expected in LINEAGE.items():
            self.assertEqual(release_tag(version), expected, version)

    def test_macosx_payload_is_architecture_neutral(self):
        plist = (AR / "MacOSX/com.apple.Boot.plist").read_text(encoding="latin-1")
        self.assertIn("<key>Kernel Flags</key>", plist)
        self.assertNotIn("Kernel Architecture", plist)
        self.assertNotIn("x86_64", plist)
        self.assertNotIn("i386", plist)
        self.assertNotIn("AppleTV Mode", plist)

    def test_appletv_payload_is_separate_and_excluded(self):
        project = (AR / "system_config.xcodeproj/project.pbxproj").read_text(encoding="latin-1")
        apple = (AR / "AppleTV/com.apple.Boot.plist").read_text(encoding="latin-1")
        self.assertIn("<key>Kernel Architecture</key>", apple)
        self.assertIn("<string>x86_64</string>", apple)

        mac_start = project.index("C604AAB40FB48C6100A70743 /* MacOSX */ = {")
        mac_end = project.index("\n\t\t};", mac_start)
        mac = project[mac_start:mac_end]
        self.assertIn("C604AAB30FB48C6100A70743 /* CopyFiles */", mac)
        self.assertIn("BA4289090FB87DFA00D7F339 /* PBXTargetDependency */", mac)
        self.assertNotIn("AppleTV", mac)
        self.assertNotIn("ARCHS", mac)
        self.assertNotIn("VALID_ARCHS", mac)

        dep_start = project.index("BA4289090FB87DFA00D7F339 /* PBXTargetDependency */ = {")
        dep_end = project.index("\n\t\t};", dep_start)
        dep = project[dep_start:dep_end]
        self.assertIn("target = BA4288CE0FB87AE400D7F339 /* man page */;", dep)
        self.assertNotIn("AppleTV", dep)

    def test_macosx_copy_phase_uses_only_macosx_plist(self):
        project = (AR / "system_config.xcodeproj/project.pbxproj").read_text(encoding="latin-1")
        start = project.index("C604AAB30FB48C6100A70743 /* CopyFiles */ = {")
        end = project.index("\n\t\t};", start)
        phase = project[start:end]
        self.assertIn("dstPath = /Library/Preferences/SystemConfiguration;", phase)
        self.assertIn("C604AABD0FB48C8800A70743 /* com.apple.Boot.plist in CopyFiles */", phase)
        self.assertNotIn("BootLogo", phase)
        self.assertNotIn("AppleTV", phase)

    def test_intel_manpage_is_not_mutated_into_unproven_ppc_semantics(self):
        manual = (AR / "com.apple.Boot.plist.mxml").read_text(encoding="latin-1")
        self.assertIn('"i386" or "x86_64"', manual)
        self.assertNotIn("ppc64", manual)
        self.assertNotIn("arch=ppc", manual)

    def test_manifest_records_target_boundary(self):
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertTrue(m["architecture_review"]["macosx_plist_architecture_neutral"])
        self.assertTrue(m["architecture_review"]["appletv_x86_64_payload_excluded_from_ppc_acceptance"])

if __name__ == "__main__":
    unittest.main()
