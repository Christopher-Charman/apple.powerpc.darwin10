"""Source-graph guard for autofs-154 Snow PowerPC dependency closure."""
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
AUT = ROOT / "src/powerpc/autofs-154"
PROJECT = AUT / "autofs.xcode/project.pbxproj"
MANIFEST = ROOT / "patches/autofs-154-source-dependency-boundary.json"
SUITE = ROOT / "tools/native-ppc-qualification-suite.sh"
GATE = ROOT / "tools/native-autofs-154-ppc-build.sh"

class AutofsDependencyBoundaryTests(unittest.TestCase):
    def test_direct_framework_set_is_bounded(self):
        text = PROJECT.read_text(encoding="utf-8")
        frameworks = set(re.findall(r"/\\* ([^*]+\\.framework) in Frameworks \\*/", text))
        self.assertEqual(frameworks, {
            "CoreFoundation.framework",
            "DirectoryService.framework",
            "NetFS.framework",
            "SystemConfiguration.framework",
        })
        self.assertNotRegex(text, r"/\\* [^*]+\\.(?:a|dylib) in Frameworks \\*/")

    def test_open_framework_producers_are_represented(self):
        for path in (
            ROOT / "src/powerpc/CF-550.43",
            ROOT / "src/powerpc/DirectoryService-621.12",
            ROOT / "src/powerpc/configd-293.8",
        ):
            self.assertTrue(path.is_dir(), path)

    def test_netfs_is_sdk_boundary_not_release_project(self):
        project = PROJECT.read_text(encoding="utf-8")
        mount_url = (AUT / "mount_url/mount_url.c").read_text(encoding="latin-1")
        release = (ROOT / "source-releases/10.6.8.json").read_text(encoding="utf-8")
        self.assertIn("/System/Library/Frameworks/NetFS.framework", project)
        self.assertIn("#include <NetFS/URLMount.h>", mount_url)
        self.assertNotIn('"project": "NetFS"', release)

    def test_darwinbuild_records_autofs_without_netfs_project(self):
        plist = (ROOT / "tooling/darwinbuild/plists/10A432.plist").read_text(encoding="utf-8")
        start = plist.index("\t\tautofs = {")
        end = plist.index("\n\t\tautomake = {", start)
        block = plist[start:end]
        self.assertIn("version = 154;", block)
        for dep in ("CF,", "DirectoryService,", "configd,", "xnu,"):
            self.assertIn(dep, block)
        self.assertNotIn("NetFS", block)

    def test_manifest_and_native_gate_boundary(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertFalse(data["source_mutation"])
        self.assertFalse(data["netfs"]["oss_release_project"])
        self.assertIn("closed-framework", data["direct_frameworks"][3]["classification"])
        gate = GATE.read_text(encoding="utf-8")
        self.assertIn("Darwin 10 required", gate)
        self.assertIn("PowerPC host required", gate)
        self.assertIn('-target "autofs"', gate)
        self.assertIn("runtime_mount=not_performed", gate)
        self.assertIn("run_gate autofs", SUITE.read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
