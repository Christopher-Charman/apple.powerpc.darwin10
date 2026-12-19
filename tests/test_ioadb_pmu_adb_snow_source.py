"""Regression guard for restored IOADBFamily PMU-backed ADB consumer."""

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
PATCH = ROOT / "patches/IOADBFamily-6-pmu-adb-ppc.patch"
MANIFEST = ROOT / "patches/IOADBFamily-6-pmu-adb-ppc.json"
GATE = ROOT / "tools/native-ioadbfamily-6-pmu-adb-ppc-build.sh"
PMU = ROOT / "historical/reconstructions/ApplePMU-snow-adapter/pmu.cpp"

ACTIVE_TREE = "894750c7a79597a68534e56a230e12b2e96a9443"
DONOR_TREE = "2a1a5e26636168143bdff3a3def412f004ffea1c"

EXPECTED_SOURCES = (
    "IOADBBus.cpp",
    "IOADBController.cpp",
    "IOADBControllerUserClient.cpp",
    "IOADBDevice.cpp",
    "IOPMUADBController.cpp",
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


class IOADBPMUConsumerAcceptanceTests(unittest.TestCase):
    def test_current_tree_is_donor_source_plus_single_project_delta(self):
        self.assertEqual(git_object(ACTIVE_PATH), ACTIVE_TREE)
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

    def test_cumulative_patch_is_exact_donor_to_current_project_delta(self):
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

    def test_pmu_source_header_and_personality_are_restored(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        source_phase = project_block(
            project, "\t\t089C1676FE841209C02AAC07 = {"
        )
        header_phase = project_block(
            project, "\t\t089C1674FE841209C02AAC07 = {"
        )

        source_names = []
        for build_id in re.findall(r"^\s+([0-9A-F]{24}),$", source_phase, re.M):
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

        self.assertEqual(tuple(source_names), EXPECTED_SOURCES)
        self.assertIn("58531EEE035E0DCE04CA2A11", header_phase)
        self.assertIn("<key>IOPMUADBController</key>", project)
        self.assertIn("<string>IOPMUADBController</string>", project)
        self.assertIn("<string>AppleMacIODevice</string>", project)
        self.assertIn("<string>adb</string>", project)
        self.assertEqual(project.count("VALID_ARCHS = ppc;"), 1)

    def test_pmu_consumer_uses_only_reconstructed_dynamic_contract(self):
        source = (
            ACTIVE / "platform/drvApplePMU/IOPMUADBController.cpp"
        ).read_text(encoding="latin-1")
        provider = PMU.read_text(encoding="utf-8")

        self.assertIn('waitForService(serviceMatching("ApplePMU"))', source)
        self.assertNotIn('#include "ApplePMU', source)
        self.assertNotIn("<ApplePMU", source)

        for selector in (
            "sendMiscCommand",
            "registerForPMUInterrupts",
            "deRegisterClient",
        ):
            self.assertIn('callPlatformFunction("' + selector + '"', source)
            self.assertIn('isEqualTo("' + selector + '")', provider)

        for field in ("command", "sLength", "sBuffer", "rLength", "rBuffer"):
            self.assertIn(field, source)
            self.assertIn(field, provider)

    def test_manifest_and_source_graph_pin_current_acceptance(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_tree_sha"], ACTIVE_TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], DONOR_TREE)
        self.assertEqual(manifest["source_blob_mutation"], "none")
        restored = manifest["restored_pmu_boundary"]
        self.assertTrue(restored["compiled"])
        self.assertTrue(restored["exported_header"])
        self.assertTrue(restored["personality_published"])
        self.assertFalse(manifest["apple_pmu_provider"]["active_source_promoted"])

        graph = (ROOT / "tools/verify_source_graph.py").read_text(encoding="utf-8")
        self.assertIn(
            "'src/powerpc/IOADBFamily-6': ('" + ACTIVE_TREE + "', 15),",
            graph,
        )

    def test_native_gate_is_compile_link_only(self):
        gate = GATE.read_text(encoding="utf-8")
        for token in (
            "NATIVE_IOADBFAMILY_6_PMU_ADB_PPC_BUILD",
            "-target IOADBFamily",
            "-buildstyle Deployment",
            "SDKROOT=macosx10.6",
            "MACOSX_DEPLOYMENT_TARGET=10.6",
            "ARCHS=ppc",
            "VALID_ARCHS=ppc",
            "IOADBFamily.kext",
        ):
            self.assertIn(token, gate)
        for forbidden in ("kextload", "kextutil", "kmutil"):
            self.assertNotIn(forbidden, gate)


if __name__ == "__main__":
    unittest.main()
