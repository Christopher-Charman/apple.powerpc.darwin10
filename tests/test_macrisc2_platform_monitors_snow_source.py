"""Snow source/API/build-policy closure for AppleMacRISC2PE runtime targets."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DONOR = ROOT / "src/releases/10.5.8/AppleMacRISC2PE-187.0.5"
ACTIVE = ROOT / "src/powerpc/AppleMacRISC2PE-187.0.5"
PROJECT = "AppleMacRISC2PE.xcodeproj/project.pbxproj"
PATCH = ROOT / "patches/AppleMacRISC2PE-187.0.5-platform-monitors-ppc.patch"
MANIFEST = ROOT / "patches/AppleMacRISC2PE-187.0.5-platform-monitors-ppc.json"
GATE = ROOT / "tools/native-macrisc2pe-187.0.5-ppc-build.sh"

DONOR_TREE = "3f27ade4fda1d317cd8e38fd9ac78594a6d89cb8"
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


def tree_blobs(treeish):
    out = {}
    for line in git_output("ls-tree", "-r", treeish).splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            out[name] = (mode, sha)
    return out


def config_block(project, config_id):
    start = project.index("\t\t" + config_id + " /*")
    end = project.index("\n\t\t};", start) + len("\n\t\t};")
    return project[start:end]


class AppleMacRISC2SnowSourceTests(unittest.TestCase):
    def test_donor_identity_and_project_only_delta(self):
        self.assertEqual(
            git_output("rev-parse", "HEAD:src/releases/10.5.8/AppleMacRISC2PE-187.0.5"),
            DONOR_TREE,
        )
        self.assertEqual(
            git_output("rev-parse", "HEAD:src/powerpc/AppleMacRISC2PE-187.0.5"),
            ACTIVE_TREE,
        )
        donor = tree_blobs("HEAD:src/releases/10.5.8/AppleMacRISC2PE-187.0.5")
        active = tree_blobs("HEAD:src/powerpc/AppleMacRISC2PE-187.0.5")
        self.assertEqual(set(donor), set(active))
        self.assertEqual({p for p in active if active[p] != donor[p]}, {PROJECT})

    def test_runtime_target_set_is_explicit_ppc_and_pfparse_is_excluded(self):
        project = (ACTIVE / PROJECT).read_text(encoding="utf-8")
        for target, configs in TARGET_CONFIGS.items():
            for ident in configs:
                block = config_block(project, ident)
                self.assertIn("ARCHS = ppc;", block, (target, ident))
                self.assertIn("VALID_ARCHS = ppc;", block, (target, ident))

        for ident in PFPARSE_CONFIGS:
            block = config_block(project, ident)
            self.assertNotIn("ARCHS = ppc;", block)
            self.assertNotIn("VALID_ARCHS = ppc;", block)

        for target in (
            "IOPlatformFunction",
            "Portable_PlatformMonitor",
            "PB5_1_PlatformMonitor",
            "Portable2003_PlatformMonitor",
            "Portable2004_PlatformMonitor",
        ):
            self.assertIn("/* " + target + " */;", project)
        self.assertIn("name = PFParse;", project)

    def test_snow_platform_cpu_pm_and_userclient_contracts_exist(self):
        platform = (
            ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/IOPlatformExpert.h"
        ).read_text(encoding="utf-8")
        cpu = (
            ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/IOCPU.h"
        ).read_text(encoding="utf-8")
        userclient = (
            ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/IOUserClient.h"
        ).read_text(encoding="utf-8")
        system_exports = (
            ROOT / "src/powerpc/xnu-1504.15.3/config/System6.0.ppc.exports"
        ).read_text(encoding="utf-8")
        unsupported = (
            ROOT / "src/powerpc/xnu-1504.15.3/config/Unsupported.ppc.exports"
        ).read_text(encoding="utf-8")

        for token in ("platformAdjustService", "callPlatformFunction", "PMRegisterDevice"):
            self.assertIn(token, platform)
        for token in ("startCPU", "haltCPU", "signalCPU", "getCPUNumber"):
            self.assertIn(token, cpu)
        self.assertIn("getTargetAndMethodForIndex", userclient)
        for token in ("_ml_enable_nap", "_ml_ppc_sleep", "_ml_set_processor_speed"):
            self.assertIn(token, system_exports)
        self.assertIn("_ml_set_processor_voltage", unsupported)

    def test_active_provider_contracts_cover_macrisc2_calls(self):
        keylargo = (
            ROOT / "src/powerpc/AppleKeyLargo-172.3.1/AppleKeyLargo.h"
        ).read_text(encoding="latin-1")
        mpic = (
            ROOT / "src/powerpc/AppleMPIC-1.5.3/AppleMPIC.h"
        ).read_text(encoding="latin-1")
        graphics = (
            ROOT
            / "src/powerpc/IOGraphics-392.1/IOGraphicsFamily/IOKit/graphics/IOGraphicsTypesPrivate.h"
        ).read_text(encoding="latin-1")
        pmu = (
            ROOT / "docs/provenance/ApplePMU-snow-client-contract.md"
        ).read_text(encoding="utf-8")

        for token in (
            "keyLargo_getHostKeyLargo",
            "keyLargo_setPowerSupply",
            "keyLargo_syncTimeBase",
            "keyLargo_turnOffIO",
        ):
            self.assertIn(token, keylargo)
        for token in (
            "mpic_getProvider",
            "mpic_getIPIVector",
            "mpic_setUpForSleep",
            "mpic_dispatchIPI",
        ):
            self.assertIn(token, mpic)
        self.assertIn("kIOFBLowPowerAggressiveness", graphics)
        for token in ("MacRISC2CPU", "sleepNow", "setSpeedNow", "cpuReset"):
            self.assertIn(token, pmu)

    def test_manifest_and_graph_pin_track_acceptance(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["immutable_donor_tree_sha"], DONOR_TREE)
        self.assertEqual(manifest["active_tree_sha"], ACTIVE_TREE)
        self.assertNotIn("PFParse", manifest["accepted_targets"])
        self.assertEqual(manifest["excluded_target"]["name"], "PFParse")

        graph = (ROOT / "tools/verify_source_graph.py").read_text(encoding="utf-8")
        self.assertIn(
            "'src/powerpc/AppleMacRISC2PE-187.0.5': ('"
            + ACTIVE_TREE
            + "', 30),",
            graph,
        )

    def test_patch_replays_against_immutable_donor(self):
        subprocess.check_call(
            [
                "git",
                "apply",
                "--check",
                "--directory=src/releases/10.5.8/AppleMacRISC2PE-187.0.5",
                str(PATCH),
            ],
            cwd=str(ROOT),
        )

    def test_native_gate_is_compile_link_only(self):
        gate = GATE.read_text(encoding="utf-8")
        for token in (
            "NATIVE_MACRISC2PE_187_0_5_PPC_BUILD",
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
            "NATIVE_MACRISC2PE_187_0_5_PPC_BUILD_PASS",
        ):
            self.assertIn(token, gate)
        for forbidden in ("kextload", "kextutil", "kmutil", "launchctl"):
            self.assertNotIn(forbidden, gate)


if __name__ == "__main__":
    unittest.main()
