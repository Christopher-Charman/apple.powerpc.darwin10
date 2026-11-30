"""Contract for AppleMacRISC4PE donor-to-working-source promotion."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/AppleMacRISC4PE-204.0.9"
DONOR = ROOT / "src/releases/10.5.8/AppleMacRISC4PE-204.0.9"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
MANIFEST = ROOT / "patches/AppleMacRISC4PE-204.0.9-snow-source.json"
TREE = "83eef0342bb954fd7d8f999ea796f3e776586272"
COMMIT = "2da5ad05042ee400eee42c47542922b351f8281c"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT), universal_newlines=True,
    ).strip()


def normalized(text):
    return " ".join(text.split())


class AppleMacRISC4PESnowSourceTests(unittest.TestCase):
    def test_active_and_donor_trees_are_identical(self):
        self.assertEqual(git_object("src/powerpc/AppleMacRISC4PE-204.0.9"), TREE)
        self.assertEqual(
            git_object("src/releases/10.5.8/AppleMacRISC4PE-204.0.9"), TREE
        )

    def test_cpu_virtuals_match_snow_iocpu(self):
        donor_h = normalized((ACTIVE / "MacRISC4CPU.h").read_text(encoding="latin-1"))
        cpu_h = normalized((XNU / "iokit/IOKit/IOCPU.h").read_text(encoding="latin-1"))

        signatures = (
            "virtual void initCPU(bool boot)",
            "virtual void quiesceCPU(void)",
            "virtual kern_return_t startCPU(vm_offset_t start_paddr, vm_offset_t arg_paddr)",
            "virtual void haltCPU(void)",
            "virtual void signalCPU(IOCPU *target)",
            "virtual void enableCPUTimeBase(bool enable)",
            "virtual const OSSymbol *getCPUName(void)",
        )
        for signature in signatures:
            signature = normalized(signature)
            self.assertIn(signature, donor_h)
            self.assertIn(signature, cpu_h)

    def test_platform_expert_contract_remains_in_snow_xnu(self):
        donor_h = (ACTIVE / "MacRISC4PE.h").read_text(encoding="latin-1")
        expert_h = (XNU / "iokit/IOKit/IOPlatformExpert.h").read_text(encoding="latin-1")
        apple_h = (
            XNU / "iokit/IOKit/platform/ApplePlatformExpert.h"
        ).read_text(encoding="latin-1")
        root_h = (XNU / "iokit/IOKit/pwr_mgt/RootDomain.h").read_text(encoding="latin-1")

        self.assertIn("class MacRISC4PE : public ApplePlatformExpert", donor_h)
        self.assertIn("class ApplePlatformExpert : public IODTPlatformExpert", apple_h)
        for symbol in (
            "platformAdjustService",
            "PMInstantiatePowerDomains",
            "PMRegisterDevice",
            "callPlatformFunction",
        ):
            self.assertIn(symbol, donor_h)
            self.assertIn(symbol, expert_h)
        self.assertIn("static IOPMrootDomain * construct( void );", root_h)

    def test_recovered_platform_dependencies_are_active(self):
        self.assertTrue((ROOT / "src/powerpc/AppleKeyLargo-172.3.1").is_dir())
        self.assertTrue((ROOT / "src/powerpc/AppleMPIC-1.5.3").is_dir())
        self.assertTrue((ROOT / "src/powerpc/AppleMacRiscPCI-3.4").is_dir())
        self.assertTrue(
            (
                ROOT
                / "src/powerpc/AppleMacRISC2PE-187.0.5/IOPlatformFunction/IOPlatformFunction.cpp"
            ).is_file()
        )
        self.assertTrue((ROOT / "src/powerpc/AppleI2C-400.0.3").is_dir())

    def test_ppci2c_timebase_dependency_is_restored(self):
        cpu = (ACTIVE / "MacRISC4CPU.cpp").read_text(encoding="latin-1")
        i2c_h = (
            ROOT / "src/powerpc/AppleI2C-400.0.3/PPCI2CInterface.h"
        ).read_text(encoding="latin-1")

        self.assertIn('#define kU3IIC "PPCI2CInterface.i2c-uni-n"', cpu)
        for symbol in (
            "openI2CBus",
            "closeI2CBus",
            "setCombinedMode",
            "setStandardSubMode",
            "readI2CBus",
            "writeI2CBus",
        ):
            self.assertIn(symbol, cpu)
            self.assertIn(symbol, i2c_h)

    def test_ppc32_architecture_boundary_is_preserved(self):
        project = (
            ACTIVE / "AppleMacRISC4PE.xcodeproj/project.pbxproj"
        ).read_text(encoding="latin-1")
        cpu = (ACTIVE / "MacRISC4CPU.cpp").read_text(encoding="latin-1")

        self.assertIn("VALID_ARCHS = ppc;", project)
        self.assertGreaterEqual(project.count('OTHER_CFLAGS = "-D_BIG_ENDIAN";'), 3)
        self.assertGreaterEqual(
            project.count('PER_ARCH_CPLUSPLUSFLAGS_ppc = "-mno-string";'), 3
        )
        self.assertIn("(void *)(UInt32)&buf", cpu)

    def test_manifest_records_zero_mutation_and_ppc32_boundary(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["upstream_commit"], COMMIT)
        self.assertEqual(manifest["mutation"], "none")
        self.assertIn("PPC32", manifest["architecture_boundary"])
        self.assertIn("IOPMU", manifest["external_runtime_provider_boundary"][0])


if __name__ == "__main__":
    unittest.main()
