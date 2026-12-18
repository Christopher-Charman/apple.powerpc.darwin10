"""Regression guard for MacRISC2 explicit PPC architecture hardening."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/AppleMacRISC2PE-187.0.5"
DONOR_PATH = "src/releases/10.5.8/AppleMacRISC2PE-187.0.5"
ACTIVE = ROOT / ACTIVE_PATH
PROJECT = "AppleMacRISC2PE.xcodeproj/project.pbxproj"
PATCH = ROOT / "patches/AppleMacRISC2PE-187.0.5-explicit-ppc-arch.patch"
MANIFEST = ROOT / "patches/AppleMacRISC2PE-187.0.5-explicit-ppc-arch.json"
PRIOR_MANIFEST = ROOT / "patches/AppleMacRISC2PE-187.0.5-platform-monitors-ppc.json"
GATE = ROOT / "tools/native-applemacrisc2pe-ppc-build.sh"

DONOR_TREE = "3f27ade4fda1d317cd8e38fd9ac78594a6d89cb8"
PRIOR_ACCEPTED_TREE = "28284ca57517a9e8e3b1a117ea9c9a21311911ab"
ACTIVE_TREE = "5c9a9a84d54c80ae4718416b1e7e3875f379dfb0"

TARGET_CONFIGS = {
    "AppleMacRISC2PE": (
        "17929D860B93E011009C14FB",
        "17929D870B93E011009C14FB",
        "17929D880B93E011009C14FB",
    ),
    "IOPlatformFunction": (
        "17929D720B93E011009C14FB",
        "17929D730B93E011009C14FB",
        "17929D740B93E011009C14FB",
    ),
    "Portable_PlatformMonitor": (
        "17929D760B93E011009C14FB",
        "17929D770B93E011009C14FB",
        "17929D780B93E011009C14FB",
    ),
    "PB5_1_PlatformMonitor": (
        "17929D7A0B93E011009C14FB",
        "17929D7B0B93E011009C14FB",
        "17929D7C0B93E011009C14FB",
    ),
    "Portable2003_PlatformMonitor": (
        "17929D7E0B93E011009C14FB",
        "17929D7F0B93E011009C14FB",
        "17929D800B93E011009C14FB",
    ),
    "Portable2004_PlatformMonitor": (
        "17929D820B93E011009C14FB",
        "17929D830B93E011009C14FB",
        "17929D840B93E011009C14FB",
    ),
}
PFPARSE_CONFIGS = (
    "17929D8A0B93E011009C14FB",
    "17929D8B0B93E011009C14FB",
    "17929D8C0B93E011009C14FB",
)


def git_output(*args):
    return subprocess.check_output(
        ["git", *args], cwd=str(ROOT), universal_newlines=True
    ).strip()


def config_block(project, config_id):
    start = project.index("\t\t" + config_id + " /*")
    end = project.index("\n\t\t};", start) + len("\n\t\t};")
    return project[start:end]


class MacRISC2ExplicitPPCArchTests(unittest.TestCase):
    def test_current_and_prior_acceptance_trees_are_distinct_and_pinned(self):
        self.assertEqual(git_output("rev-parse", "HEAD:" + ACTIVE_PATH), ACTIVE_TREE)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        prior = json.loads(PRIOR_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["immutable_donor_tree_sha"], DONOR_TREE)
        self.assertEqual(manifest["prior_acceptance"]["active_tree_sha"], PRIOR_ACCEPTED_TREE)
        self.assertEqual(manifest["active_tree_sha"], ACTIVE_TREE)
        self.assertEqual(prior["source_tree_sha"], PRIOR_ACCEPTED_TREE)

    def test_all_accepted_runtime_configs_select_and_validate_ppc(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for target, config_ids in TARGET_CONFIGS.items():
            for config_id in config_ids:
                block = config_block(project, config_id)
                self.assertIn("ARCHS = ppc;", block, (target, config_id))
                self.assertIn("VALID_ARCHS = ppc;", block, (target, config_id))
        self.assertEqual(project.count("ARCHS = ppc;"), 18)
        self.assertEqual(project.count("VALID_ARCHS = ppc;"), 18)

    def test_pfparse_remains_outside_runtime_ppc_policy(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for config_id in PFPARSE_CONFIGS:
            block = config_block(project, config_id)
            self.assertNotIn("ARCHS = ppc;", block)
            self.assertNotIn("VALID_ARCHS = ppc;", block)

    def test_cumulative_patch_replays_against_immutable_donor(self):
        subprocess.check_call(
            [
                "git", "apply", "--check",
                "--directory=" + DONOR_PATH,
                str(PATCH),
            ],
            cwd=str(ROOT),
        )

    def test_native_gate_is_snow_pinned_and_requires_full_runtime_graph(self):
        gate = GATE.read_text(encoding="utf-8")
        for token in (
            "NATIVE_APPLEMACRISC2PE_PPC_BUILD",
            "-target AppleMacRISC2PE",
            "SDKROOT=macosx10.6",
            "MACOSX_DEPLOYMENT_TARGET=10.6",
            "ARCHS=ppc",
            "VALID_ARCHS=ppc",
            "AppleMacRISC2PE",
            "IOPlatformFunction",
            "Portable_PlatformMonitor",
            "PB5_1_PlatformMonitor",
            "Portable2003_PlatformMonitor",
            "Portable2004_PlatformMonitor",
            "NATIVE_APPLEMACRISC2PE_PPC_BUILD_PASS",
        ):
            self.assertIn(token, gate)
        self.assertNotIn("dependency_binary_not_emitted", gate)
        for forbidden in ("kextload", "kextutil", "kmutil", "launchctl"):
            self.assertNotIn(forbidden, gate)

    def test_graph_pin_tracks_cumulative_tree(self):
        graph = (ROOT / "tools/verify_source_graph.py").read_text(encoding="utf-8")
        self.assertIn(
            "'src/powerpc/AppleMacRISC2PE-187.0.5': ('"
            + ACTIVE_TREE
            + "', 30),",
            graph,
        )


if __name__ == "__main__":
    unittest.main()
