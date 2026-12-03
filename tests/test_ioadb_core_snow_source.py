"""Source/build guard for the Snow PPC IOADB core split."""

import difflib
import json
import re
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
ACTIVE_TREE = "42f6b32802beffb62eed375cf25eb519415df19a"
DONOR_TREE = "2a1a5e26636168143bdff3a3def412f004ffea1c"

CORE_SOURCE_NAMES = (
    "IOADBBus.cpp",
    "IOADBController.cpp",
    "IOADBControllerUserClient.cpp",
    "IOADBDevice.cpp",
)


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


def project_block(project, marker):
    start = project.index(marker)
    end = project.index("\n\t\t};", start)
    return project[start:end]


class IOADBCoreSnowSourceTests(unittest.TestCase):
    def test_active_tree_is_donor_implementation_plus_project_only_delta(self):
        self.assertEqual(git_object(ACTIVE_PATH), ACTIVE_TREE)
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)

        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_tree_sha"], ACTIVE_TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], DONOR_TREE)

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

    def test_exact_project_patch_is_recorded(self):
        donor = (DONOR / PROJECT).read_text(encoding="latin-1")
        active = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        path = ACTIVE_PATH + "/" + PROJECT
        expected = "".join(
            difflib.unified_diff(
                donor.splitlines(keepends=True),
                active.splitlines(keepends=True),
                fromfile="a/" + path,
                tofile="b/" + path,
            )
        )
        self.assertEqual(PATCH.read_text(encoding="utf-8"), expected)

    def test_active_source_phase_contains_only_four_core_sources(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        phase = project_block(
            project, "\t\t089C1676FE841209C02AAC07 = {"
        )

        source_names = []
        for build_id in re.findall(r"^\s+([0-9A-F]{24}),$", phase, re.M):
            match = re.search(
                r"\t\t" + build_id
                + r" = \{.*?fileRef = ([0-9A-F]{24});.*?\n\t\t\};",
                project,
                re.S,
            )
            self.assertIsNotNone(match, build_id)
            file_id = match.group(1)
            file_match = re.search(
                r"\t\t" + file_id + r" = \{(.*?)\n\t\t\};",
                project,
                re.S,
            )
            self.assertIsNotNone(file_match, file_id)
            path_match = re.search(r"path = ([^;]+);", file_match.group(1))
            self.assertIsNotNone(path_match, file_id)
            source_names.append(path_match.group(1))

        self.assertEqual(tuple(source_names), CORE_SOURCE_NAMES)
        self.assertNotIn("IOPMUADBController.cpp", phase)

    def test_pmu_subclass_is_preserved_as_source_but_not_built_exported_or_matched(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        headers = project_block(
            project, "\t\t089C1674FE841209C02AAC07 = {"
        )

        self.assertTrue(
            (ACTIVE / "platform/drvApplePMU/IOPMUADBController.cpp").is_file()
        )
        self.assertTrue(
            (ACTIVE / "platform/drvApplePMU/IOPMUADBController.h").is_file()
        )
        self.assertNotIn("58531EEE035E0DCE04CA2A11", headers)
        self.assertNotIn("<key>IOPMUADBController</key>", project)
        self.assertNotIn("<string>IOPMUADBController</string>", project)

        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        boundary = manifest["excluded_pmu_boundary"]
        self.assertFalse(boundary["compiled"])
        self.assertFalse(boundary["exported_header"])
        self.assertFalse(boundary["personality_published"])
        self.assertIn("ApplePMU", boundary["reason"])

    def test_core_is_explicit_ppc_and_provider_neutral(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        self.assertEqual(project.count("VALID_ARCHS = ppc;"), 1)
        self.assertIn("MODULE_NAME = com.apple.iokit.IOADBFamily;", project)
        self.assertIn("PRODUCT_NAME = IOADBFamily;", project)

        # No concrete IOKit personality remains in the core bundle.
        self.assertNotIn("<key>IOKitPersonalities</key>", project)

    def test_core_interfaces_consumed_by_cuda_remain_donor_identical(self):
        controller = (
            ACTIVE / "IOKit/adb/IOADBController.h"
        ).read_text(encoding="latin-1")
        device = (
            ACTIVE / "IOKit/adb/IOADBDevice.h"
        ).read_text(encoding="latin-1")
        bus = (
            ACTIVE / "IOKit/adb/IOADBBus.h"
        ).read_text(encoding="latin-1")

        self.assertIn("class IOADBController", controller)
        self.assertIn("class IOADBDevice", device)
        self.assertIn("class IOADBBus", bus)

        for relative in (
            "IOKit/adb/IOADBController.h",
            "IOKit/adb/IOADBDevice.h",
            "IOKit/adb/IOADBBus.h",
            "IOADBBus/IOADBController.cpp",
            "IOADBBus/IOADBDevice.cpp",
        ):
            self.assertEqual(
                (ACTIVE / relative).read_bytes(),
                (DONOR / relative).read_bytes(),
                relative,
            )


if __name__ == "__main__":
    unittest.main()
