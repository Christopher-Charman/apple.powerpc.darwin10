"""Historical core-only IOADB acceptance guard plus current-state compatibility."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/IOADBFamily-6"
DONOR_PATH = "src/releases/10.5.8/IOADBFamily-6"
ACTIVE = ROOT / ACTIVE_PATH
DONOR = ROOT / DONOR_PATH
PROJECT = "IOADBFamily.pbproj/project.pbxproj"
PATCH = ROOT / "patches/IOADBFamily-6-core-ppc.patch"
MANIFEST = ROOT / "patches/IOADBFamily-6-core-ppc.json"

CURRENT_ACTIVE_TREE = "894750c7a79597a68534e56a230e12b2e96a9443"
CORE_ACCEPTED_TREE = "42f6b32802beffb62eed375cf25eb519415df19a"
DONOR_TREE = "2a1a5e26636168143bdff3a3def412f004ffea1c"


def git_output(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    )


def git_object(path):
    return git_output("rev-parse", "HEAD:" + path).strip()


def tree_blobs(path):
    result = {}
    for line in git_output("ls-tree", "-r", "HEAD:" + path).splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[name] = (mode, sha)
    return result


class IOADBCoreHistoricalAcceptanceTests(unittest.TestCase):
    def test_current_tree_still_has_only_a_project_metadata_delta(self):
        self.assertEqual(git_object(ACTIVE_PATH), CURRENT_ACTIVE_TREE)
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)

        active = tree_blobs(ACTIVE_PATH)
        donor = tree_blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))
        self.assertEqual(
            {path for path in active if active[path] != donor[path]},
            {PROJECT},
        )
        for path in active:
            if path != PROJECT:
                self.assertEqual(active[path], donor[path], path)

    def test_core_only_manifest_remains_a_point_in_time_acceptance_record(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_tree_sha"], CORE_ACCEPTED_TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], DONOR_TREE)
        self.assertEqual(
            manifest["mutation"],
            "project-build-policy-and-PMU-exclusion-only",
        )
        boundary = manifest["excluded_pmu_boundary"]
        self.assertFalse(boundary["compiled"])
        self.assertFalse(boundary["exported_header"])
        self.assertFalse(boundary["personality_published"])

    def test_historical_core_patch_keeps_its_exact_bounded_operations(self):
        patch = PATCH.read_text(encoding="utf-8")
        self.assertIn("+\t\t\t\tVALID_ARCHS = ppc;", patch)
        self.assertIn("-\t<key>IOKitPersonalities</key>", patch)
        self.assertIn("-\t\t<key>IOPMUADBController</key>", patch)
        self.assertIn("-\t\t\t\t58531EEE035E0DCE04CA2A11,", patch)
        self.assertIn("-\t\t\t\t58531EED035E0DCE04CA2A11,", patch)

    def test_follow_on_acceptance_restores_pmu_surface_without_source_edits(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        self.assertEqual(project.count("VALID_ARCHS = ppc;"), 1)
        self.assertIn("<key>IOKitPersonalities</key>", project)
        self.assertIn("<key>IOPMUADBController</key>", project)
        self.assertIn("<string>IOPMUADBController</string>", project)
        self.assertIn("58531EEE035E0DCE04CA2A11", project)
        self.assertIn("58531EED035E0DCE04CA2A11", project)
        self.assertTrue(
            (ROOT / "docs/provenance/IOADBFamily-6-pmu-adb-snow-source.md").is_file()
        )
        self.assertTrue(
            (ROOT / "patches/IOADBFamily-6-pmu-adb-ppc.json").is_file()
        )

    def test_core_interfaces_remain_donor_identical(self):
        for relative in (
            "IOKit/adb/IOADBController.h",
            "IOKit/adb/IOADBDevice.h",
            "IOKit/adb/IOADBBus.h",
            "IOADBBus/IOADBController.cpp",
            "IOADBBus/IOADBDevice.cpp",
            "platform/drvApplePMU/IOPMUADBController.cpp",
            "platform/drvApplePMU/IOPMUADBController.h",
        ):
            self.assertEqual(
                (ACTIVE / relative).read_bytes(),
                (DONOR / relative).read_bytes(),
                relative,
            )


if __name__ == "__main__":
    unittest.main()
