"""Source/KPI guard for promoted AppleMPIC-1.5.3 PowerPC source."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/AppleMPIC-1.5.3"
DONOR = ROOT / "src/releases/10.5.8/AppleMPIC-1.5.3"
XNU = ROOT / "src/releases/10.6.8/xnu-1504.15.3"
PCI = ROOT / "src/releases/10.6.8/IOPCIFamily-144"
MANIFEST = ROOT / "patches/AppleMPIC-1.5.3-ppc-promotion.json"
TREE = "370a2e9ce18a1cc30458ea1120166a42e65e79b6"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


class AppleMPICPromotionTests(unittest.TestCase):
    def test_active_tree_is_exact_donor_tree(self):
        self.assertEqual(git_object("src/powerpc/AppleMPIC-1.5.3"), TREE)
        self.assertEqual(git_object("src/releases/10.5.8/AppleMPIC-1.5.3"), TREE)

    def test_existing_build_contract_is_ppc_big_endian(self):
        project = (ACTIVE / "AppleMPIC.pbproj/project.pbxproj").read_text(
            encoding="latin-1"
        )
        header = (ACTIVE / "AppleMPIC.h").read_text(encoding="latin-1")

        self.assertIn("VALID_ARCHS = ppc;", project)
        self.assertIn('OTHER_CFLAGS = "-D_BIG_ENDIAN";', project)
        self.assertIn("KERNEL_MODULE = YES;", project)
        self.assertIn("#if defined( __ppc__ )", header)
        self.assertIn("eieio()", header)
        self.assertIn("lwbrx(a)", header)
        self.assertIn("stwbrx", header)

    def test_snow_interrupt_controller_abi_matches_ppc32_overrides(self):
        header = (XNU / "iokit/IOKit/IOInterruptController.h").read_text(
            encoding="latin-1"
        )
        source = (ACTIVE / "AppleMPIC.h").read_text(encoding="latin-1")

        self.assertIn("#if __LP64__", header)
        self.assertIn("typedef long IOInterruptVectorNumber;", header)
        self.assertIn(
            "virtual bool vectorCanBeShared(IOInterruptVectorNumber vectorNumber",
            header,
        )
        self.assertIn("vectorCanBeShared(long vectorNumber", source)
        self.assertIn("initVector(long vectorNumber", source)
        self.assertIn("disableVectorHard(long vectorNumber", source)
        self.assertIn("enableVector(long vectorNumber", source)

    def test_snow_platform_and_pci_contracts_exist(self):
        platform = (XNU / "iokit/IOKit/IOPlatformExpert.h").read_text(
            encoding="latin-1"
        )
        pci = (PCI / "IOKit/pci/IOPCIDevice.h").read_text(encoding="latin-1")
        source = (ACTIVE / "AppleMPIC.cpp").read_text(encoding="latin-1")

        self.assertIn("registerInterruptController(OSSymbol *name", platform)
        self.assertIn(
            "extendedFindPCICapability( UInt32 capabilityID, IOByteCount * offset",
            pci,
        )
        self.assertIn("configRead32( UInt8 offset )", pci)
        self.assertIn("configWrite32( UInt8 offset, UInt32 data )", pci)
        self.assertIn("extendedFindPCICapability", source)
        self.assertIn("configWrite32", source)
        self.assertIn("registerInterruptController", source)

    def test_required_snow_headers_exist(self):
        for relative in (
            "iokit/IOKit/IOLib.h",
            "iokit/IOKit/IOService.h",
            "iokit/IOKit/IODeviceTreeSupport.h",
            "iokit/IOKit/IODeviceMemory.h",
            "iokit/IOKit/IOPlatformExpert.h",
            "bsd/sys/kdebug.h",
            "osfmk/ppc/proc_reg.h",
        ):
            self.assertTrue((XNU / relative).is_file(), relative)

    def test_manifest_records_identity_preserving_promotion(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["donor_tree_sha"], TREE)
        self.assertEqual(manifest["mutation"], "none")
        self.assertEqual(manifest["architecture"], "ppc")


if __name__ == "__main__":
    unittest.main()
