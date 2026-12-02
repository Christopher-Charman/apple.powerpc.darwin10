"""Source/API guard for the identity-preserving AppleHeathrow PPC dependency."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/AppleHeathrow-122.0.3"
ACTIVE = ROOT / ACTIVE_PATH
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
MANIFEST = ROOT / "patches/AppleHeathrow-122.0.3-snow-source.json"
TREE = "0e659c956a8461d098f0b1ae31e5e53757e458f7"
UPSTREAM_COMMIT = "0b31bd35d3e94029d7fc0d6fbf21ac1859c22e18"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT), universal_newlines=True,
    ).strip()


class AppleHeathrowSnowSourceTests(unittest.TestCase):
    def test_identity_manifest_and_ppc_project(self):
        self.assertEqual(git_object(ACTIVE_PATH), TREE)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_tree_sha"], TREE)
        self.assertEqual(manifest["upstream_tree_sha"], TREE)
        self.assertEqual(manifest["upstream_commit"], UPSTREAM_COMMIT)
        self.assertEqual(manifest["mutation"], "none")
        project = (ACTIVE / "AppleHeathrow.pbproj/project.pbxproj").read_text(
            encoding="latin-1"
        )
        self.assertIn("MODULE_NAME = com.apple.platform.AppleHeathrow;", project)
        self.assertIn("PRODUCT_NAME = AppleHeathrow;", project)
        self.assertIn("VALID_ARCHS = ppc;", project)

    def test_snow_platform_superclass_and_service_contracts_are_present(self):
        header = (ACTIVE / "Heathrow.h").read_text(encoding="latin-1")
        macio = (
            XNU / "iokit/IOKit/platform/AppleMacIO.h"
        ).read_text(encoding="latin-1")
        service = (XNU / "iokit/IOKit/IOService.h").read_text(encoding="latin-1")
        platform = (XNU / "iokit/IOKit/IOPlatformExpert.h").read_text(
            encoding="latin-1"
        )
        self.assertIn("class Heathrow : public AppleMacIO", header)
        for symbol in ("start", "processNub", "publishBelow"):
            self.assertIn(symbol, macio)
        for symbol in (
            "registerInterrupt", "enableInterrupt", "PMinit",
            "joinPMtree", "registerPowerDriver",
        ):
            self.assertIn(symbol, service)
        for symbol in (
            "getChipSetType", "setCPUInterruptProperties",
            "registerInterruptController",
        ):
            self.assertIn(symbol, platform)

    def test_interrupt_controller_layout_matches_ppc32_assumptions(self):
        header = (ACTIVE / "Heathrow.h").read_text(encoding="latin-1")
        source = (ACTIVE / "Heathrow.cpp").read_text(encoding="latin-1")
        interrupts = (
            XNU / "iokit/IOKit/IOInterruptController.h"
        ).read_text(encoding="latin-1")
        types = (XNU / "iokit/IOKit/IOTypes.h").read_text(encoding="latin-1")
        self.assertIn("class HeathrowInterruptController : public IOInterruptController", header)
        self.assertIn(
            "initInterruptController(IOService *provider,", header
        )
        self.assertIn(
            "interruptController->initInterruptController(provider, heathrowBaseAddress)",
            source,
        )
        self.assertIn("typedef long IOInterruptVectorNumber;", interrupts)
        for field in (
            "interruptActive", "interruptDisabledSoft",
            "interruptDisabledHard", "interruptRegistered",
            "nub", "source", "target", "handler", "refCon",
        ):
            self.assertIn(field, interrupts)
        for method in (
            "vectorCanBeShared", "getVectorType", "disableVectorHard",
            "enableVector", "causeVector", "handleInterrupt",
        ):
            self.assertIn(method, header)
            self.assertIn(method, interrupts)
        self.assertIn("typedef IOVirtualAddress    IOLogicalAddress;", types)

    def test_snow_device_tree_and_dbdma_contracts_cover_source(self):
        source = (ACTIVE / "Heathrow.cpp").read_text(encoding="latin-1")
        dt = (XNU / "iokit/IOKit/IODeviceTreeSupport.h").read_text(
            encoding="latin-1"
        )
        dbdma = (XNU / "iokit/IOKit/ppc/IODBDMA.h").read_text(
            encoding="latin-1"
        )
        self.assertIn("IODTMatchNubWithKeys", source)
        self.assertIn("IODTMatchNubWithKeys", dt)
        for symbol in (
            "IODBDMAChannelRegisters", "IODBDMAReset",
            "IOGetDBDMABranchSelect", "IOGetDBDMACommandPtr",
            "IOGetDBDMAInterruptSelect", "IOGetDBDMAWaitSelect",
            "IOSetDBDMABranchSelect", "IOSetDBDMACommandPtr",
            "IOSetDBDMAInterruptSelect", "IOSetDBDMAWaitSelect",
        ):
            self.assertIn(symbol, source)
            self.assertIn(symbol, dbdma)

    def test_heathrow_platform_selectors_close_audio_consumer_edge(self):
        source = (ACTIVE / "Heathrow.cpp").read_text(encoding="latin-1")
        mux = (
            ROOT
            / "src/powerpc/AppleOnboardAudio-258.3.1/AppleLegacyAudio/AudioHardwareMux.cpp"
        ).read_text(encoding="latin-1")
        power = (
            ROOT
            / "src/powerpc/AppleOnboardAudio-258.3.1/AppleLegacyAudio/AudioHardwarePower.cpp"
        ).read_text(encoding="latin-1")
        selectors = (
            "heathrow_writeRegUInt8",
            "heathrow_safeWriteRegUInt8",
            "heathrow_safeReadRegUInt8",
            "heathrow_safeWriteRegUInt32",
            "heathrow_safeReadRegUInt32",
        )
        for selector in selectors:
            self.assertIn('OSSymbol::withCString("'+selector+'")', source)
            self.assertIn("functionName == " + selector, source)
        for selector in ("heathrow_safeReadRegUInt8", "heathrow_writeRegUInt8"):
            self.assertIn(selector, mux)
        self.assertIn("heathrow_safeWriteRegUInt32", power)


if __name__ == "__main__":
    unittest.main()
