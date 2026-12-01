"""Source/API guards for promoted Kiwi ATA PowerPC sources."""

import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
ATA = ROOT / "src/powerpc/IOATAFamily-251.0.1"
PCI = ROOT / "src/powerpc/IOPCIFamily-144"

ATA_ROOT = ROOT / "src/powerpc/AppleKiwiATA-102.3.2"
ROOT_DRIVER = ROOT / "src/powerpc/AppleKiwiRoot-105.3.1"

ATA_TREE = "5c121d7eba9493f155e736d2659240c7e8c05899"
ROOT_TREE = "6ded1c6d0b6e892973642fed5eface7e8fd20679"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


class KiwiATAPromotionTests(unittest.TestCase):
    def test_active_trees_are_exact_donors(self):
        for active, donor, tree in (
            (
                "src/powerpc/AppleKiwiATA-102.3.2",
                "src/releases/10.5.8/AppleKiwiATA-102.3.2",
                ATA_TREE,
            ),
            (
                "src/powerpc/AppleKiwiRoot-105.3.1",
                "src/releases/10.5.8/AppleKiwiRoot-105.3.1",
                ROOT_TREE,
            ),
        ):
            self.assertEqual(git_object(active), tree)
            self.assertEqual(git_object(donor), tree)

    def test_existing_projects_are_ppc_only(self):
        ata_project = (
            ATA_ROOT / "AppleKiwiATA.pbproj/project.pbxproj"
        ).read_text(encoding="latin-1")
        root_project = (
            ROOT_DRIVER / "AppleKiwiRoot.pbproj/project.pbxproj"
        ).read_text(encoding="latin-1")

        self.assertIn("VALID_ARCHS = ppc;", ata_project)
        self.assertIn("VALID_ARCHS = ppc;", root_project)
        self.assertIn('OTHER_CFLAGS = "-D_BIG_ENDIAN";', root_project)

    def test_root_controller_provider_chain_is_preserved(self):
        ata_h = (ATA_ROOT / "AppleKiwiATA.h").read_text(encoding="latin-1")
        ata_cpp = (ATA_ROOT / "AppleKiwiATA.cpp").read_text(encoding="latin-1")
        root_h = (ROOT_DRIVER / "AppleKiwiRoot.h").read_text(
            encoding="latin-1"
        )
        root_cpp = (ROOT_DRIVER / "AppleKiwiRoot.cpp").read_text(
            encoding="latin-1"
        )

        self.assertIn('#include "AppleKiwiRoot.h"', ata_h)
        self.assertIn("class AppleKiwiATA : public IOPCIATA", ata_h)
        self.assertIn("AppleKiwiRoot* chipRoot", ata_h)
        self.assertIn("chipRoot = (AppleKiwiRoot*) getProvider()->getProvider()", ata_cpp)
        self.assertIn("new AppleKiwiDevice", root_cpp)
        self.assertIn("class AppleKiwiDevice : public IOService", root_h)

    def test_embedded_root_header_matches_consumed_interface(self):
        old = (
            ATA_ROOT / "AppleKiwiRoot.h"
        ).read_text(encoding="latin-1")
        new = (
            ROOT_DRIVER / "AppleKiwiRoot.h"
        ).read_text(encoding="latin-1")
        controller = (ATA_ROOT / "AppleKiwiATA.cpp").read_text(
            encoding="latin-1"
        )

        self.assertIn("virtual void getLock(bool lock)", old)
        self.assertIn("virtual void getLock(bool lock)", new)
        methods = set(re.findall(r"chipRoot->([A-Za-z_][A-Za-z0-9_]*)\s*\(", controller))
        self.assertEqual(methods, {"getLock"})
        self.assertNotIn("IOService\t\t* myProvider;", old)
        self.assertIn("IOService\t\t* myProvider;", new)

    def test_snow_ioata_contract_covers_controller_overrides(self):
        ioata = (ATA / "IOATAController.h").read_text(encoding="latin-1")
        pciata = (ATA / "IOPCIATA.h").read_text(encoding="latin-1")
        header = (ATA_ROOT / "AppleKiwiATA.h").read_text(encoding="latin-1")

        for symbol in (
            "provideBusInfo",
            "selectConfig",
            "getConfig",
            "executeCommand",
            "handleDeviceInterrupt",
            "handleTimeout",
            "checkTimeout",
            "startDMA",
            "configureTFPointers",
            "selectIOTiming",
        ):
            self.assertIn(symbol, header)
            self.assertTrue(symbol in ioata or symbol in pciata, symbol)

    def test_snow_pci_and_interrupt_contracts_cover_root(self):
        pci = (PCI / "IOKit/pci/IOPCIDevice.h").read_text(
            encoding="latin-1"
        )
        interrupt = (
            XNU / "iokit/IOKit/IOInterruptController.h"
        ).read_text(encoding="latin-1")
        root_cpp = (ROOT_DRIVER / "AppleKiwiRoot.cpp").read_text(
            encoding="latin-1"
        )
        root_h = (ROOT_DRIVER / "AppleKiwiRoot.h").read_text(
            encoding="latin-1"
        )

        self.assertIn("setBusMasterEnable", pci)
        self.assertIn("mapDeviceMemoryWithRegister", pci)
        self.assertIn("setBusMasterEnable", root_cpp)
        self.assertIn("mapDeviceMemoryWithRegister", root_cpp)
        self.assertIn("typedef long IOInterruptVectorNumber;", interrupt)
        for symbol in (
            "getInterruptType",
            "getInterruptHandlerAddress",
            "handleInterrupt",
            "vectorCanBeShared",
            "initVector",
            "disableVectorHard",
            "enableVector",
        ):
            self.assertIn(symbol, interrupt)
            self.assertIn(symbol, root_h)

    def test_snow_platform_function_call_surface_exists(self):
        service = (XNU / "iokit/IOKit/IOService.h").read_text(
            encoding="latin-1"
        )
        root_cpp = (ROOT_DRIVER / "AppleKiwiRoot.cpp").read_text(
            encoding="latin-1"
        )

        self.assertIn("virtual IOReturn callPlatformFunction( const OSSymbol *", service)
        self.assertIn("virtual IOReturn callPlatformFunction( const char *", service)
        self.assertIn("callPlatformFunction(callName", root_cpp)
        self.assertIn("kATARemovedEvent", root_cpp)

    def test_manifests_record_identity_preserving_promotion(self):
        for path, tree in (
            ("patches/AppleKiwiATA-102.3.2-snow-source.json", ATA_TREE),
            ("patches/AppleKiwiRoot-105.3.1-snow-source.json", ROOT_TREE),
        ):
            manifest = json.loads((ROOT / path).read_text())
            self.assertEqual(manifest["source_tree_sha"], tree)
            self.assertEqual(manifest["recovered_source_tree_sha"], tree)
            self.assertEqual(manifest["mutation"], "none")


if __name__ == "__main__":
    unittest.main()
