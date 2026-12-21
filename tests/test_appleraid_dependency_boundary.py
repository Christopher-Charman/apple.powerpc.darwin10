"""Source/dependency guard for AppleRAID-4.0.6."""
import json
import pathlib
import plistlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAID = ROOT / "src/powerpc/AppleRAID-4.0.6"
PROJECT = RAID / "AppleRAID.xcodeproj/project.pbxproj"
INFO = RAID / "AppleRAID-Info.plist"
MANIFEST = ROOT / "patches/AppleRAID-4.0.6-source-dependency-boundary.json"
GATE = ROOT / "tools/native-appleraid-4.0.6-ppc-build.sh"
SUITE = ROOT / "tools/native-ppc-qualification-suite.sh"

def object_text(project, object_id):
    match = re.search(rf"(?ms)^\t\t{object_id} /\* .*?^\t\t\}};", project)
    if not match:
        raise AssertionError(f"missing Xcode project object {object_id}")
    return match.group()

class AppleRAIDDependencyBoundaryTests(unittest.TestCase):
    def test_aggregate_target_builds_three_project_targets(self):
        project = PROJECT.read_text(encoding="utf-8")
        aggregate = object_text(project, "59532CD30682625600CA9D0A")
        self.assertIn("name = AppleRAID;", aggregate)
        for dep_id in (
            "59532CE50682639100CA9D0A",
            "59532CE70682639100CA9D0A",
            "598B5C3406C31578002F076B",
        ):
            self.assertIn(dep_id, aggregate)
        self.assertIn("target = 59CD7BC60634F4FC00F84FF8 /* AppleRAIDKext */;", project)
        self.assertIn("target = 59532CCE068261AC00CA9D0A /* AppleRAIDLib */;", project)
        self.assertIn("target = 59532D250682697700CA9D0A /* artest */;", project)

    def test_kext_storage_contract_is_satisfied(self):
        info = plistlib.loads(INFO.read_bytes())
        libs = info["OSBundleLibraries"]
        self.assertEqual(info["IOKitPersonalities"]["AppleRAID"]["IOProviderClass"], "IOMedia")
        self.assertEqual(libs["com.apple.iokit.IOStorageFamily"], "1.6")
        storage = plistlib.loads((ROOT / "src/powerpc/IOStorageFamily-116.1.41/Info.plist").read_bytes())
        self.assertEqual(storage["CFBundleVersion"], "1.6.3")
        self.assertTrue((ROOT / "src/powerpc/IOStorageFamily-116.1.41/IOMedia.h").is_file())
        self.assertTrue((ROOT / "src/powerpc/xnu-1504.15.3").is_dir())

    def test_user_library_open_source_providers_are_represented(self):
        source = (RAID / "AppleRAIDUserLib.c").read_text(encoding="latin-1")
        for include in (
            "<CoreFoundation/CoreFoundation.h>",
            "<IOKit/IOKitLib.h>",
            "<IOKit/storage/IOMedia.h>",
        ):
            self.assertIn("#include " + include, source)
        for path in (
            ROOT / "src/powerpc/CF-550.43",
            ROOT / "src/powerpc/IOKitUser-514.16.50",
            ROOT / "src/powerpc/IOStorageFamily-116.1.41",
            ROOT / "src/powerpc/xnu-1504.15.3",
        ):
            self.assertTrue(path.is_dir(), path)

    def test_artest_mediakit_is_diagnostic_only_closed_boundary(self):
        project = PROJECT.read_text(encoding="utf-8")
        artest = (RAID / "artest.c").read_text(encoding="latin-1")
        phase = object_text(project, "59532D240682697700CA9D0A")
        self.assertEqual(
            set(re.findall(r"/\* ([^*]+(?:\.framework|\.a)) in Frameworks \*/", phase)),
            {"CoreFoundation.framework","IOKit.framework","MediaKit.framework","libAppleRAID.a"},
        )
        self.assertIn("#include <MediaKit/MKMedia.h>", artest)
        self.assertIn("#include <MediaKit/MKMediaAccess.h>", artest)
        release = (ROOT / "source-releases/10.6.8.json").read_text(encoding="utf-8")
        self.assertNotIn('"project": "MediaKit"', release)
        kext = object_text(project, "59CD7BC60634F4FC00F84FF8")
        self.assertNotIn("MediaKit.framework", kext)

    def test_darwinbuild_records_represented_core_dependencies(self):
        plist = (ROOT / "tooling/darwinbuild/plists/10A432.plist").read_text(encoding="utf-8")
        start = plist.index("\t\tAppleRAID = {")
        end = plist.index("\n\t\tAppleRTL8139Ethernet = {", start)
        block = plist[start:end]
        self.assertIn("version = 4.0.6;", block)
        for dep in ("CF,", "IOKitUser,", "IOStorageFamily,", "xnu,"):
            self.assertIn(dep, block)

    def test_manifest_and_native_gate_boundary(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertFalse(data["source_mutation"])
        self.assertFalse(data["diagnostic"]["mediakit_oss_release_project"])
        self.assertIn("diagnostic tool only", data["diagnostic"]["classification"])
        gate = GATE.read_text(encoding="utf-8")
        self.assertIn('target="AppleRAID"', gate)
        self.assertIn("artest_execution=not_performed", gate)
        self.assertIn("raid_lvm_mutation=not_performed", gate)
        self.assertIn("run_gate appleraid", SUITE.read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
