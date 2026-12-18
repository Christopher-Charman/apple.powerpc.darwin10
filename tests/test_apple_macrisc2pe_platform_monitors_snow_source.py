"""Regression guard for AppleMacRISC2PE platform/monitor PPC32 acceptance."""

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
MANIFEST = ROOT / "patches/AppleMacRISC2PE-187.0.5-platform-monitors-ppc.json"
PATCH = ROOT / "patches/AppleMacRISC2PE-187.0.5-platform-monitors-ppc.patch"
GATE = ROOT / "tools/native-applemacrisc2pe-ppc-build.sh"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
PCI = ROOT / "src/powerpc/IOPCIFamily-144"
PMU = ROOT / "historical/reconstructions/ApplePMU-snow-adapter/pmu.cpp"

PRIOR_ACCEPTED_TREE = "28284ca57517a9e8e3b1a117ea9c9a21311911ab"
ACTIVE_TREE = "5c9a9a84d54c80ae4718416b1e7e3875f379dfb0"
DONOR_TREE = "3f27ade4fda1d317cd8e38fd9ac78594a6d89cb8"

MONITOR_CONFIG_IDS = {
    "Portable_PlatformMonitor": ("17929D76", "17929D77", "17929D78"),
    "PB5_1_PlatformMonitor": ("17929D7A", "17929D7B", "17929D7C"),
    "Portable2003_PlatformMonitor": ("17929D7E", "17929D7F", "17929D80"),
    "Portable2004_PlatformMonitor": ("17929D82", "17929D83", "17929D84"),
}
MAIN_CONFIG_IDS = ("17929D86", "17929D87", "17929D88")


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


def config_block(project, config_id):
    # Historical PBX IDs are longer than the stable eight-character prefixes
    # used by this regression. Match the unique prefix, then enter its settings.
    start = project.index("\t\t" + config_id)
    settings = project.index("buildSettings = {", start)
    end = project.index("\n\t\t\t};", settings)
    return project[settings:end]


class AppleMacRISC2PEPlatformAcceptanceTests(unittest.TestCase):
    def test_tree_identity_and_project_only_delta_are_pinned(self):
        self.assertEqual(git_object(ACTIVE_PATH), ACTIVE_TREE)
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)

        active = tree_blobs(ACTIVE_PATH)
        donor = tree_blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))
        self.assertEqual(
            {name for name in active if active[name] != donor[name]},
            {PROJECT},
        )
        for name in active:
            if name.endswith((".c", ".cpp", ".h", ".s", ".S")):
                self.assertEqual(active[name], donor[name], name)

    def test_monitor_targets_are_explicitly_ppc_only(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for target, config_ids in MONITOR_CONFIG_IDS.items():
            self.assertIn("name = " + target + ";", project)
            for config_id in config_ids:
                self.assertIn("VALID_ARCHS = ppc;", config_block(project, config_id))

        for config_id in MAIN_CONFIG_IDS:
            block = config_block(project, config_id)
            self.assertIn("VALID_ARCHS = ppc;", block)
            self.assertIn('OTHER_CFLAGS = "-D_BIG_ENDIAN";', block)

        self.assertEqual(
            sum(
                line.strip() == "VALID_ARCHS = ppc;"
                for line in project.splitlines()
            ),
            18,
        )

    def test_main_runtime_target_graph_is_locked(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for source in (
            "IOPMSlotsMacRISC2.cpp",
            "IOPMUSBMacRISC2.cpp",
            "MacRISC2.cpp",
            "MacRISC2CPU.cpp",
            "UniN.cpp",
            "IOPlatformMonitor.cpp",
        ):
            self.assertIn(source + " in Sources", project)

        for dependency in (
            "IOPlatformFunction",
            "Portable_PlatformMonitor",
            "PB5_1_PlatformMonitor",
            "Portable2003_PlatformMonitor",
            "Portable2004_PlatformMonitor",
        ):
            self.assertIn("/* " + dependency + " */", project)

    def test_snow_kpi_and_platform_dependencies_remain_represented(self):
        platform = (XNU / "iokit/IOKit/IOPlatformExpert.h").read_text(
            encoding="latin-1"
        )
        cpu = (XNU / "iokit/IOKit/IOCPU.h").read_text(encoding="latin-1")
        machine = (XNU / "osfmk/ppc/machine_routines.h").read_text(
            encoding="latin-1"
        )
        service = (XNU / "iokit/IOKit/IOService.h").read_text(encoding="latin-1")
        pci = (PCI / "IOKit/pci/IOPCIDevice.h").read_text(encoding="latin-1")

        for token in ("platformAdjustService", "callPlatformFunction", "PMRegisterDevice"):
            self.assertIn(token, platform)
        for token in ("initCPU(bool boot)", "quiesceCPU(void)", "haltCPU(void)"):
            self.assertIn(token, cpu)
        self.assertIn("ml_processor_register", machine)
        for token in ("PMinit", "joinPMtree", "registerPowerDriver"):
            self.assertIn(token, service)
        for token in ("configRead8", "configRead16", "configWrite16"):
            self.assertIn(token, pci)

        for relative in (
            "src/powerpc/AppleKeyLargo-172.3.1",
            "src/powerpc/AppleMPIC-1.5.3",
            "src/powerpc/IOPCIFamily-144",
        ):
            self.assertTrue((ROOT / relative).is_dir(), relative)

    def test_applepmu_is_dynamic_runtime_boundary_not_link_dependency(self):
        cpu = (ACTIVE / "MacRISC2CPU.cpp").read_text(encoding="latin-1")
        self.assertIn('waitForService(serviceMatching("ApplePMU"))', cpu)
        self.assertNotIn('#include "ApplePMU', cpu)
        self.assertNotIn("<ApplePMU", cpu)
        for selector in ("sleepNow", "setSpeedNow", "cpuReset"):
            self.assertIn(selector, cpu)
            self.assertIn(selector, PMU.read_text(encoding="utf-8"))
        self.assertIn("callPlatformFunction", cpu)

    def test_patch_replays_on_pristine_donor(self):
        subprocess.check_call(
            [
                "git",
                "apply",
                "--check",
                "--directory=" + DONOR_PATH,
                str(PATCH),
            ],
            cwd=str(ROOT),
        )

    def test_manifest_records_bounded_acceptance(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_tree_sha"], PRIOR_ACCEPTED_TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], DONOR_TREE)
        self.assertEqual(manifest["mutation"], "xcode-build-settings-only")
        self.assertEqual(manifest["source_blob_mutation"], "none")
        self.assertEqual(manifest["changed_files"], [PROJECT])
        self.assertIn("PFParse", manifest["excluded_target"])
        self.assertEqual(
            manifest["apple_pmu_runtime_boundary"]["selectors"],
            ["sleepNow", "setSpeedNow", "cpuReset"],
        )
        self.assertIn("no compile", manifest["validation_boundary"].lower())

    def test_native_gate_is_compile_link_only(self):
        gate = GATE.read_text(encoding="utf-8")
        for token in (
            "NATIVE_APPLEMACRISC2PE_PPC_BUILD",
            "-target AppleMacRISC2PE",
            "ARCHS=ppc",
            "VALID_ARCHS=ppc",
            '*/$name.kext/Contents/MacOS/$name',
        ):
            self.assertIn(token, gate)
        for forbidden in ("kextload", "kextutil", "kmutil"):
            self.assertNotIn(forbidden, gate)


if __name__ == "__main__":
    unittest.main()
