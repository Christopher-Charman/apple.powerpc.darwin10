"""Contract for AppleMacRiscPCI donor-to-working-source promotion."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/AppleMacRiscPCI-3.4"
DONOR = ROOT / "src/releases/10.5.8/AppleMacRiscPCI-3.4"
PCI = ROOT / "src/powerpc/IOPCIFamily-144"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
MANIFEST = ROOT / "patches/AppleMacRiscPCI-3.4-snow-source.json"
TREE = "66b304681d00e10789b6df51e97ce9d548144236"
COMMIT = "3d82b8fa94ea285ecd88fc81b1497c669c5d2664"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT), universal_newlines=True,
    ).strip()


class AppleMacRiscPCISnowSourceTests(unittest.TestCase):
    def test_active_and_donor_trees_are_identical(self):
        self.assertEqual(git_object("src/powerpc/AppleMacRiscPCI-3.4"), TREE)
        self.assertEqual(git_object("src/releases/10.5.8/AppleMacRiscPCI-3.4"), TREE)

    def test_existing_ppc_personality_contract(self):
        project = (ACTIVE / "AppleMacRiscPCI.pbproj/project.pbxproj").read_text(encoding="latin-1")
        self.assertIn("VALID_ARCHS = ppc;", project)
        self.assertIn("<string>Root</string>", project)
        for personality in (
            "AppleMacDART",
            "AppleMacRiscAGP",
            "AppleMacRiscHT",
            "AppleMacRiscPCI",
            "AppleMacRiscPCIE",
            "AppleMacRiscVCI",
        ):
            self.assertIn("<key>%s</key>" % personality, project)

        for io_class in (
            "AppleDART",
            "AppleMacRiscAGP",
            "AppleMacRiscHT",
            "AppleMacRiscPCI",
            "AppleMacRiscPCIE",
            "AppleMacRiscVCI",
        ):
            self.assertIn("<string>%s</string>" % io_class, project)
        self.assertIn("com.apple.iokit.IOPCIFamily", project)

    def test_snow_pci_bridge_and_agp_signatures_match(self):
        donor_h = (ACTIVE / "AppleMacRiscPCI.h").read_text(encoding="latin-1")
        bridge_h = (PCI / "IOKit/pci/IOPCIBridge.h").read_text(encoding="latin-1")

        signatures = (
            "virtual bool configure( IOService * provider )",
            "virtual UInt32 configRead32( IOPCIAddressSpace space, UInt8 offset )",
            "virtual IOReturn setDevicePowerState( IOPCIDevice * device",
            "virtual IOPCIDevice * createNub( OSDictionary * from )",
            "virtual IOReturn saveDeviceState( IOPCIDevice * device",
            "virtual IOReturn restoreDeviceState( IOPCIDevice * device",
            "virtual IOReturn createAGPSpace( IOAGPDevice * master",
            "virtual IOReturn destroyAGPSpace( IOAGPDevice * master )",
            "virtual IORangeAllocator * getAGPRangeAllocator( IOAGPDevice * master )",
            "virtual IOOptionBits getAGPStatus( IOAGPDevice * master",
            "virtual IOReturn resetAGPDevice( IOAGPDevice * master",
            "virtual IOReturn getAGPSpace( IOAGPDevice * master",
            "virtual IOReturn commitAGPMemory( IOAGPDevice * master",
            "virtual IOReturn releaseAGPMemory( IOAGPDevice * master",
        )
        donor_norm = " ".join(donor_h.split())
        bridge_norm = " ".join(bridge_h.split())
        for signature in signatures:
            normalized = " ".join(signature.split())
            self.assertIn(normalized, donor_norm)
            self.assertIn(normalized, bridge_norm)

    def test_dart_implements_snow_mapper_contract_and_kernel_export(self):
        dart = (ACTIVE / "AppleDART.cpp").read_text(encoding="latin-1")
        mapper = (XNU / "iokit/IOKit/IOMapper.h").read_text(encoding="latin-1")
        exports = (XNU / "config/System6.0.exports").read_text(encoding="latin-1")

        for symbol in (
            "initHardware(IOService *provider)",
            "iovmAlloc(IOItemCount pages)",
            "iovmFree(ppnum_t addr, IOItemCount pages)",
            "mapAddr(IOPhysicalAddress addr)",
        ):
            self.assertIn(symbol, dart)
            self.assertIn(symbol, mapper)
        self.assertIn("pmap_find_phys", dart)
        self.assertIn("_pmap_find_phys", exports)

    def test_manifest_records_zero_mutation(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["upstream_commit"], COMMIT)
        self.assertEqual(manifest["mutation"], "none")


if __name__ == "__main__":
    unittest.main()
