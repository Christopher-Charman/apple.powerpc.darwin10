"""Regression guard for AppleMacRISC2PE PFParse host-tool source acceptance."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/AppleMacRISC2PE-187.0.5"
DONOR_PATH = "src/releases/10.5.8/AppleMacRISC2PE-187.0.5"
ACTIVE = ROOT / ACTIVE_PATH
DONOR = ROOT / DONOR_PATH
PROJECT = "AppleMacRISC2PE.xcodeproj/project.pbxproj"
PF = "IOPlatformFunction/PFParse.c"
IOPF_CPP = "IOPlatformFunction/IOPlatformFunction.cpp"
IOPF_H = "IOPlatformFunction/IOPlatformFunction.h"
MANIFEST = ROOT / "patches/AppleMacRISC2PE-187.0.5-pfparse-host-tool.json"
GATE = ROOT / "tools/native-applemacrisc2pe-pfparse-ppc-build.sh"

ACTIVE_TREE = "28284ca57517a9e8e3b1a117ea9c9a21311911ab"
DONOR_TREE = "3f27ade4fda1d317cd8e38fd9ac78594a6d89cb8"

PF_CONFIG_IDS = (
    "17929D8A0B93E011009C14FB",
    "17929D8B0B93E011009C14FB",
    "17929D8C0B93E011009C14FB",
)


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


def tree_blobs(path):
    output = subprocess.check_output(
        ["git", "ls-tree", "-r", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    )
    result = {}
    for line in output.splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[name] = (mode, sha)
    return result


def object_block(project, object_id):
    start = project.index("\t\t" + object_id)
    end = project.index("\n\t\t};", start)
    return project[start:end]


class AppleMacRISC2PEPFParseAcceptanceTests(unittest.TestCase):
    def test_component_identity_and_existing_delta_are_pinned(self):
        self.assertEqual(git_object(ACTIVE_PATH), ACTIVE_TREE)
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)

        active = tree_blobs(ACTIVE_PATH)
        donor = tree_blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))
        self.assertEqual(
            {name for name in active if active[name] != donor[name]},
            {PROJECT},
        )
        for source in (PF, IOPF_CPP, IOPF_H):
            self.assertEqual(active[source], donor[source], source)

    def test_pfparse_is_source_complete_host_tool_without_arch_pin(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        target = object_block(project, "B00EEA8D0416BED705CE0DA1")
        self.assertIn("isa = PBXToolTarget;", target)
        self.assertIn("productInstallPath = /usr/local/bin;", target)
        self.assertIn("dependencies = (\n\t\t\t);", target)

        sources = object_block(project, "B00EEA8A0416BED705CE0DA1")
        self.assertIn("PFParse.c in Sources", sources)
        self.assertIn("IOPlatformFunction.cpp in Sources", sources)
        self.assertEqual(sources.count(" in Sources */"), 2)

        for config_id in PF_CONFIG_IDS:
            block = object_block(project, config_id)
            self.assertIn('OTHER_CFLAGS = "-DPFPARSE";', block)
            self.assertIn("PRODUCT_NAME = PFParse;", block)
            self.assertNotIn("ARCHS", block)
            self.assertNotIn("VALID_ARCHS", block)

    def test_pfparse_source_exposes_user_space_parser_contract(self):
        pf = (ACTIVE / PF).read_text(encoding="latin-1")
        header = (ACTIVE / IOPF_H).read_text(encoding="latin-1")
        implementation = (ACTIVE / IOPF_CPP).read_text(encoding="latin-1")

        for token in (
            "int main(int argc",
            "gDoStandardTests",
            "PerformStandardTests();",
            "fgets (line, 1023, stdin)",
        ):
            self.assertIn(token, pf)

        self.assertIn("#ifdef PFPARSE", header)
        self.assertIn("#\tinclude <stdio.h>", header)
        self.assertIn("#\tinclude <libkern/OSTypes.h>", header)

        self.assertIn("#ifndef PFPARSE", implementation)
        for token in ("getNextCommand", "scanSubCommand", "scanCommand"):
            self.assertIn(token, implementation)

    def test_manifest_locks_bounded_host_tool_acceptance(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_tree_sha"], ACTIVE_TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], DONOR_TREE)
        self.assertEqual(manifest["pfparse_mutation"], "none")
        self.assertEqual(manifest["source_blob_mutation"], "none")
        self.assertEqual(
            manifest["target"]["sources"],
            [PF, IOPF_CPP],
        )
        self.assertIn(
            "host-native",
            manifest["project_architecture_policy"],
        )
        self.assertIn("no native compile/link", manifest["validation_boundary"])

    def test_native_gate_is_compile_link_inspection_only(self):
        gate = GATE.read_text(encoding="utf-8")
        for token in (
            "NATIVE_APPLEMACRISC2PE_PFPARSE_PPC_BUILD",
            "-target PFParse",
            "SDKROOT=macosx10.6",
            "MACOSX_DEPLOYMENT_TARGET=10.6",
            "ARCHS=ppc",
            "VALID_ARCHS=ppc",
            "expected thin ppc PFParse executable",
        ):
            self.assertIn(token, gate)
        for forbidden in ("kextload", "kextutil", "kmutil"):
            self.assertNotIn(forbidden, gate)


if __name__ == "__main__":
    unittest.main()
