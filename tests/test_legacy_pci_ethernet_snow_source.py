"""Source/API guards for promoted legacy PCI Ethernet PPC32 drivers."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NETWORK = ROOT / "src/powerpc/IONetworkingFamily-65.2.1"
PCI = ROOT / "src/powerpc/IOPCIFamily-144/IOKit/pci/IOPCIDevice.h"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
PROJECTS = {
    "Apple3Com3C90x-10": {
        "project": "Apple3Com3C90x.pbproj/project.pbxproj",
        "manifest": "patches/Apple3Com3C90x-10-ppc32-arch.json",
        "ppc_constraints": 1,
        "header": "3C90x.h",
    },
    "AppleIntel8255x-19": {
        "project": "AppleIntel8255x.xcodeproj/project.pbxproj",
        "manifest": "patches/AppleIntel8255x-19-ppc32-arch.json",
        "ppc_constraints": 2,
        "header": "i82557.h",
    },
}

def git_object(path):
    return subprocess.check_output(["git", "rev-parse", "HEAD:" + path], cwd=str(ROOT), universal_newlines=True).strip()

def tree_blobs(path):
    out = subprocess.check_output(["git", "ls-tree", "-r", "HEAD:" + path], cwd=str(ROOT), universal_newlines=True)
    result = {}
    for line in out.splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[name] = (mode, sha)
    return result

class LegacyPCIEthernetPromotionTests(unittest.TestCase):
    def test_tree_identities_and_project_only_deltas(self):
        for name, meta in PROJECTS.items():
            manifest = json.loads((ROOT / meta["manifest"]).read_text(encoding="utf-8"))
            active_path = "src/powerpc/" + name
            donor_path = "src/releases/10.5.8/" + name
            self.assertEqual(git_object(active_path), manifest["source_tree_sha"])
            self.assertEqual(git_object(donor_path), manifest["recovered_source_tree_sha"])
            active = tree_blobs(active_path)
            donor = tree_blobs(donor_path)
            self.assertEqual(set(active), set(donor))
            changed = {n for n in active if active[n] != donor[n]}
            self.assertEqual(changed, {meta["project"]})
            for path in active:
                if path.endswith((".c", ".cpp", ".h", ".s", ".S")):
                    self.assertEqual(active[path], donor[path], path)

    def test_ppc32_build_policy_and_intel_embedded_boundary(self):
        for name, meta in PROJECTS.items():
            source = (ROOT / "src/powerpc" / name / meta["project"]).read_text(encoding="latin-1")
            count = sum(line.strip() == "VALID_ARCHS = ppc;" for line in source.splitlines())
            self.assertEqual(count, meta["ppc_constraints"])
        intel = (ROOT / "src/powerpc/AppleIntel8255x-19/AppleIntel8255x.xcodeproj/project.pbxproj").read_text(encoding="latin-1")
        self.assertEqual(sum(line.strip() == "VALID_ARCHS = i386;" for line in intel.splitlines()), 1)
        manifest = json.loads((ROOT / PROJECTS["AppleIntel8255x-19"]["manifest"]).read_text(encoding="utf-8"))
        self.assertIn("Deployment-Embedded (retains VALID_ARCHS = i386)", manifest["architecture"]["excluded_configurations"])

    def test_snow_networking_contracts_cover_driver_surface(self):
        combined = (NETWORK / "IOEthernetController.h").read_text(encoding="latin-1") + (NETWORK / "IONetworkController.h").read_text(encoding="latin-1")
        cursor = (NETWORK / "IOMbufMemoryCursor.h").read_text(encoding="latin-1")
        for symbol in ("getHardwareAddress", "setHardwareAddress", "setPromiscuousMode", "setMulticastMode", "setMulticastList", "getPacketFilters", "outputPacket", "enable", "disable"):
            self.assertIn(symbol, combined)
        self.assertIn("class IOMbufLittleMemoryCursor", cursor)
        self.assertIn("withSpecification", cursor)
        for name, meta in PROJECTS.items():
            driver = (ROOT / "src/powerpc" / name / meta["header"]).read_text(encoding="latin-1")
            self.assertIn("IOEthernetController", driver)
            self.assertIn("IOPCIDevice", driver)

    def test_snow_pci_pm_and_ppc32_address_contracts(self):
        pci = PCI.read_text(encoding="latin-1")
        service = (XNU / "iokit/IOKit/IOService.h").read_text(encoding="latin-1")
        types = (XNU / "iokit/IOKit/IOTypes.h").read_text(encoding="latin-1")
        for symbol in ("configRead32", "configWrite32", "mapDeviceMemoryWithRegister", "setMemoryEnable", "setBusMasterEnable"):
            self.assertIn(symbol, pci)
        for symbol in ("registerPowerDriver", "setPowerState"):
            self.assertIn(symbol, service)
        self.assertIn("IOPhysicalAddress32", types)
        self.assertIn("IOPhysicalAddress64", types)
        self.assertIn("defined(__LP64__) && defined(KERNEL)", types)
        for meta in PROJECTS.values():
            manifest = json.loads((ROOT / meta["manifest"]).read_text(encoding="utf-8"))
            self.assertEqual(manifest["architecture"]["abi"], "PPC32 only")

    def test_endian_conversion_is_explicit_in_both_drivers(self):
        for name in PROJECTS:
            source = "\n".join(p.read_text(encoding="latin-1") for p in (ROOT / "src/powerpc" / name).glob("*") if p.suffix in (".c", ".cpp", ".h"))
            self.assertTrue(any(token in source for token in ("OSReadLittleInt16", "OSReadLittleInt32", "OSWriteLittleInt16", "OSWriteLittleInt32", "OSSwapHostToLittleInt16", "OSSwapHostToLittleInt32")), name)

if __name__ == "__main__":
    unittest.main()
