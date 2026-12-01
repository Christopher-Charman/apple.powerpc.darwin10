"""Contract for promoted AppleMacRISC4PE PowerPC working source."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/AppleMacRISC4PE-204.0.9"
DONOR_PATH = "src/releases/10.5.8/AppleMacRISC4PE-204.0.9"
ACTIVE = ROOT / ACTIVE_PATH
DONOR = ROOT / DONOR_PATH
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
PCI = ROOT / "src/powerpc/IOPCIFamily-144"
IOPF = (
    ROOT
    / "src/powerpc/AppleMacRISC2PE-187.0.5"
    / "IOPlatformFunction/IOPlatformFunction.h"
)
MANIFEST = ROOT / "patches/AppleMacRISC4PE-204.0.9-ppc-arch.json"

ACTIVE_TREE = "8b6c05dbe911cfa0a61c1b9202be8de5dcb39e1b"
DONOR_TREE = "83eef0342bb954fd7d8f999ea796f3e776586272"
PROJECT = "AppleMacRISC4PE.xcodeproj/project.pbxproj"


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
    blobs = {}
    for line in output.splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            blobs[name] = (mode, sha)
    return blobs


class AppleMacRISC4PEPromotionTests(unittest.TestCase):
    def test_active_and_donor_tree_identities_are_pinned(self):
        self.assertEqual(git_object(ACTIVE_PATH), ACTIVE_TREE)
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)

    def test_only_project_metadata_differs_from_donor(self):
        active = tree_blobs(ACTIVE_PATH)
        donor = tree_blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))

        changed = {name for name in active if active[name] != donor[name]}
        self.assertEqual(changed, {PROJECT})

        for name in active:
            if name.endswith((".cpp", ".h", ".c", ".s", ".S")):
                self.assertEqual(active[name], donor[name], name)

    def test_all_target_configs_explicitly_select_and_validate_ppc(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        self.assertEqual(
            sum(line.strip() == "ARCHS = ppc;" for line in project.splitlines()),
            3,
        )
        self.assertEqual(
            sum(
                line.strip() == "VALID_ARCHS = ppc;"
                for line in project.splitlines()
            ),
            3,
        )
        self.assertIn('OTHER_CFLAGS = "-D_BIG_ENDIAN";', project)
        self.assertIn('PER_ARCH_CPLUSPLUSFLAGS_ppc = "-mno-string";', project)

    def test_snow_platform_and_cpu_kpis_exist(self):
        platform = (XNU / "iokit/IOKit/IOPlatformExpert.h").read_text(
            encoding="latin-1"
        )
        cpu = (XNU / "iokit/IOKit/IOCPU.h").read_text(encoding="latin-1")
        machine = (XNU / "osfmk/ppc/machine_routines.h").read_text(
            encoding="latin-1"
        )

        for symbol in (
            "platformAdjustService",
            "callPlatformFunction",
            "PMRegisterDevice",
            "hasPMFeature",
            "hasPrivPMFeature",
        ):
            self.assertIn(symbol, platform)

        for symbol in (
            "initCPU(bool boot)",
            "quiesceCPU(void)",
            "startCPU(vm_offset_t start_paddr",
            "haltCPU(void)",
            "signalCPU(IOCPU *target)",
            "enableCPUTimeBase(bool enable)",
        ):
            self.assertIn(symbol, cpu)

        for symbol in (
            "ml_processor_register",
            "ml_processor_info_t",
            "ml_ppc_sleep",
            "ml_phys_write",
        ):
            self.assertIn(symbol, machine)

    def test_snow_power_and_pci_contracts_exist(self):
        service = (XNU / "iokit/IOKit/IOService.h").read_text(
            encoding="latin-1"
        )
        root_domain = (XNU / "iokit/IOKit/pwr_mgt/RootDomain.h").read_text(
            encoding="latin-1"
        )
        pci = (PCI / "IOKit/pci/IOPCIDevice.h").read_text(
            encoding="latin-1"
        )

        for symbol in (
            "PMinit",
            "joinPMtree",
            "registerPowerDriver",
            "setPowerState",
            "maxCapabilityForDomainState",
            "initialPowerStateForDomainState",
            "powerStateForDomainState",
        ):
            self.assertIn(symbol, service)

        self.assertIn("static IOPMrootDomain * construct", root_domain)
        self.assertIn("publishFeature", root_domain)

        for symbol in (
            "configRead8",
            "configRead16",
            "configRead32",
            "configWrite16",
            "configWrite32",
        ):
            self.assertIn(symbol, pci)

    def test_active_ioplatformfunction_surface_covers_macrisc4_usage(self):
        text = IOPF.read_text(encoding="latin-1")
        for symbol in (
            "platformFunctionMatch",
            "getCommandIterator",
            "getNextCommand",
            "withPlatformDoFunction",
        ):
            self.assertIn(symbol, text)

    def test_required_active_platform_sources_are_present(self):
        for relative in (
            "src/powerpc/AppleMacRISC2PE-187.0.5",
            "src/powerpc/AppleMPIC-1.5.3",
            "src/powerpc/AppleKeyLargo-172.3.1",
            "src/powerpc/AppleMacRiscPCI-3.4",
            "src/powerpc/AppleVIA-151.0.1",
            "src/powerpc/IOI2CFamily-111.0.2",
            "src/powerpc/AppleI2C-400.0.3",
        ):
            self.assertTrue((ROOT / relative).is_dir(), relative)

    def test_manifest_records_build_settings_only_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], ACTIVE_TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], DONOR_TREE)
        self.assertEqual(manifest["mutation"], "xcode-build-settings-only")
        self.assertEqual(manifest["source_blob_mutation"], "none")
        self.assertEqual(
            manifest["changed_files"],
            [PROJECT],
        )


if __name__ == "__main__":
    unittest.main()
