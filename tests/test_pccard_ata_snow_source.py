"""Source/API guards for promoted PowerPC PC Card ATA source."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PCCARD = ROOT / "src/powerpc/IOPCCardFamily-48"
ATA16 = ROOT / "src/powerpc/ApplePCCard16ATA-113"
ATA = ROOT / "src/powerpc/ApplePCCardATA-103.3.2"
PCI = ROOT / "src/powerpc/IOPCIFamily-144"
IOATA = ROOT / "src/powerpc/IOATAFamily-251.0.1"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"

PROJECTS = {
    "IOPCCardFamily-48": {
        "project": "IOPCCardFamily.xcodeproj/project.pbxproj",
        "manifest": "patches/IOPCCardFamily-48-ppc-arch.json",
        "constraints": 3,
        "current_tree": "75915bc4513fc6421a97c4d4f6c0601af403e807",
    },
    "ApplePCCard16ATA-113": {
        "project": "ApplePCCard16ATA.pbproj/project.pbxproj",
        "manifest": "patches/ApplePCCard16ATA-113-ppc-arch.json",
        "constraints": 1,
    },
    "ApplePCCardATA-103.3.2": {
        "project": "ApplePCCardATA.pbproj/project.pbxproj",
        "manifest": "patches/ApplePCCardATA-103.3.2-ppc-arch.json",
        "constraints": 1,
    },
}


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


def tree_blobs(path):
    out = subprocess.check_output(
        ["git", "ls-tree", "-r", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    )
    result = {}
    for line in out.splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[name] = (mode, sha)
    return result


def config_block(source, ident):
    marker = "\t\t" + ident + " /* "
    start = source.index(marker)
    end = source.index("\n\t\t};", start)
    return source[start:end]


class PCCardATAPromotionTests(unittest.TestCase):
    def test_tree_identities_and_project_only_deltas(self):
        for name, meta in PROJECTS.items():
            manifest = json.loads(
                (ROOT / meta["manifest"]).read_text(encoding="utf-8")
            )
            active_path = "src/powerpc/" + name
            donor_path = "src/releases/10.5.8/" + name
            self.assertEqual(
                git_object(active_path),
                meta.get("current_tree", manifest["source_tree_sha"]),
            )
            self.assertEqual(
                git_object(donor_path),
                manifest["recovered_source_tree_sha"],
            )
            active = tree_blobs(active_path)
            donor = tree_blobs(donor_path)
            self.assertEqual(set(active), set(donor))
            changed = {p for p in active if active[p] != donor[p]}
            self.assertEqual(changed, {meta["project"]})
            for path in active:
                if path.endswith((".c", ".cpp", ".h", ".s", ".S")):
                    self.assertEqual(active[path], donor[path], path)

    def test_only_accepted_runtime_targets_are_ppc_constrained(self):
        for name, meta in PROJECTS.items():
            source = (
                ROOT / "src/powerpc" / name / meta["project"]
            ).read_text(encoding="latin-1")
            count = sum(
                line.strip() == "VALID_ARCHS = ppc;"
                for line in source.splitlines()
            )
            self.assertGreaterEqual(count, meta["constraints"], name)

        family_project = (
            PCCARD / "IOPCCardFamily.xcodeproj/project.pbxproj"
        ).read_text(encoding="latin-1")
        for ident in (
            "5929272508984A5300AC020E",
            "5929272608984A5300AC020E",
            "5929272708984A5300AC020E",
        ):
            block = config_block(family_project, ident)
            self.assertIn("PRODUCT_NAME = ApplePMUPCCardEject;", block)

        manifest = json.loads(
            (ROOT / PROJECTS["IOPCCardFamily-48"]["manifest"]).read_text(
                encoding="utf-8"
            )
        )
        self.assertTrue(
            any(
                item.startswith("ApplePMUPCCardEject")
                for item in manifest["architecture"][
                    "excluded_targets_or_configurations"
                ]
            )
        )

    def test_snow_pci_and_service_contracts_cover_core_family(self):
        bridge = (PCCARD / "pccard/IOPCCardBridge.h").read_text(
            encoding="latin-1"
        )
        pci_bridge = (
            PCI / "IOKit/pci/IOPCIBridge.h"
        ).read_text(encoding="latin-1")
        pci_device = (
            PCI / "IOKit/pci/IOPCIDevice.h"
        ).read_text(encoding="latin-1")
        service = (
            XNU / "iokit/IOKit/IOService.h"
        ).read_text(encoding="latin-1")

        self.assertIn("public IOPCI2PCIBridge", bridge)
        for symbol in (
            "firstBusNum",
            "lastBusNum",
            "probeBus",
            "getNubResources",
            "configure",
        ):
            self.assertIn(symbol, bridge)
            self.assertIn(symbol, pci_bridge)

        for symbol in (
            "configRead8",
            "configRead16",
            "configRead32",
            "configWrite8",
            "configWrite16",
            "configWrite32",
            "mapDeviceMemoryWithRegister",
            "setMemoryEnable",
            "setBusMasterEnable",
        ):
            self.assertIn(symbol, pci_device)

        for symbol in (
            "registerService",
            "terminate",
            "messageClients",
            "joinPMtree",
            "setPowerState",
        ):
            self.assertIn(symbol, service)

    def test_pccard16_provider_contract_covers_bridge_driver(self):
        device = (PCCARD / "pccard/IOPCCard16Device.h").read_text(
            encoding="latin-1"
        )
        enabler = (PCCARD / "pccard/IOPCCard16Enabler.h").read_text(
            encoding="latin-1"
        )
        consumer = (ATA16 / "ApplePCCard16ATA.cpp").read_text(
            encoding="latin-1"
        )
        self.assertIn("class IOPCCard16Device : public IOService", device)
        self.assertIn("class IOPCCard16Enabler : public OSObject", enabler)
        for symbol in ("installEnabler", "configure", "unconfigure"):
            self.assertIn(symbol, device)
            self.assertIn(symbol, consumer)
        self.assertIn("IOPCCard16Enabler", consumer)
        self.assertIn("IOPCCard16Device", consumer)

    def test_snow_ioata_contract_covers_pccard_controller(self):
        controller = (ATA / "ApplePCCardATA.h").read_text(
            encoding="latin-1"
        )
        ioata = (IOATA / "IOATAController.h").read_text(
            encoding="latin-1"
        )
        self.assertIn("public IOATAController", controller)
        for symbol in (
            "provideBusInfo",
            "selectConfig",
            "getConfig",
            "configureTFPointers",
            "handleDeviceInterrupt",
            "synchronousIO",
        ):
            self.assertIn(symbol, controller)
            self.assertIn(symbol, ioata)

    def test_powerpc_io_ordering_and_pmu_boundary_are_explicit(self):
        devices = (PCCARD / "modules/IOPCCardDevices.cpp").read_text(
            encoding="latin-1"
        )
        pmu = (PCCARD / "pmueject/ApplePMUPCCardEject.cpp").read_text(
            encoding="latin-1"
        )
        self.assertIn("eieio();", devices)
        self.assertIn('serviceMatching("ApplePMU")', pmu)
        for symbol in (
            "registerForPMUInterrupts",
            "deRegisterClient",
            "sendMiscCommand",
        ):
            self.assertIn(symbol, pmu)

    def test_family_aggregate_does_not_depend_on_pmu_eject_target(self):
        project = (
            PCCARD / "IOPCCardFamily.xcodeproj/project.pbxproj"
        ).read_text(encoding="latin-1")
        self.assertEqual(project.count("isa = PBXTargetDependency;"), 1)
        dependency_start = project.index("/* Begin PBXTargetDependency section */")
        dependency_end = project.index("/* End PBXTargetDependency section */")
        dependency = project[dependency_start:dependency_end]
        self.assertIn("IOPCCardFamilyKext", dependency)
        self.assertNotIn("ApplePMUPCCardEject", dependency)


if __name__ == "__main__":
    unittest.main()
