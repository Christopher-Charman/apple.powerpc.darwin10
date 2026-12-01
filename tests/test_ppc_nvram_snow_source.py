"""Contracts for promoted PowerPC NVRAM working sources."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
XNU = ROOT / "src/powerpc/xnu-1504.15.3"

CORE_PATH = "src/powerpc/AppleCore99NVRAM-111.3.1"
CORE_DONOR = "src/releases/10.5.8/AppleCore99NVRAM-111.3.1"
FLASH_PATH = "src/powerpc/AppleFlashNVRAM-105.4.0"
FLASH_DONOR = "src/releases/10.5.8/AppleFlashNVRAM-105.4.0"

CORE_TREE = "82c89cd715a3dbf3c841d06d9be4fa50f73bc1e4"
FLASH_TREE = "f702567c2520ae867df97e178dbbe544fc90bc7a"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


class PPCNVRAMSnowSourceTests(unittest.TestCase):
    def test_active_trees_are_exact_donors(self):
        self.assertEqual(git_object(CORE_PATH), CORE_TREE)
        self.assertEqual(git_object(CORE_DONOR), CORE_TREE)
        self.assertEqual(git_object(FLASH_PATH), FLASH_TREE)
        self.assertEqual(git_object(FLASH_DONOR), FLASH_TREE)

    def test_snow_ionvram_controller_contract_matches(self):
        header = (
            XNU / "iokit/IOKit/nvram/IONVRAMController.h"
        ).read_text(encoding="latin-1")

        for symbol in (
            "virtual bool start(IOService *provider)",
            "virtual void sync(void)",
            "virtual IOReturn read(IOByteCount offset, UInt8 *buffer",
            "virtual IOReturn write(IOByteCount offset, UInt8 *buffer",
        ):
            self.assertIn(symbol, header)

        core_h = (ROOT / CORE_PATH / "Core99NVRAM.h").read_text(
            encoding="latin-1"
        )
        flash_h = (ROOT / FLASH_PATH / "AppleFlashNVRAM.h").read_text(
            encoding="latin-1"
        )
        for text in (core_h, flash_h):
            self.assertIn("public IONVRAMController", text)
            self.assertIn("virtual", text)
            self.assertIn("sync", text)
            self.assertIn("IOByteCount", text)

    def test_snow_controller_registration_and_mapping_exist(self):
        controller = (
            XNU / "iokit/Families/IONVRAM/IONVRAMController.cpp"
        ).read_text(encoding="latin-1")
        platform = (
            XNU / "iokit/IOKit/IOPlatformExpert.h"
        ).read_text(encoding="latin-1")
        service = (
            XNU / "iokit/IOKit/IOService.h"
        ).read_text(encoding="latin-1")

        self.assertIn("getPlatform()->registerNVRAMController(this)", controller)
        self.assertIn("registerNVRAMController", platform)
        self.assertIn("mapDeviceMemoryWithIndex", service)

        core_cpp = (ROOT / CORE_PATH / "Core99NVRAM.cpp").read_text(
            encoding="latin-1"
        )
        flash_cpp = (ROOT / FLASH_PATH / "AppleFlashNVRAM.cpp").read_text(
            encoding="latin-1"
        )
        self.assertIn("mapDeviceMemoryWithIndex(0)", core_cpp)
        self.assertIn("mapDeviceMemoryWithIndex( 0 )", flash_cpp)

    def test_core99_build_target_is_ppc_only(self):
        project = (
            ROOT
            / CORE_PATH
            / "AppleCore99NVRAM.xcodeproj/project.pbxproj"
        ).read_text(encoding="latin-1")
        self.assertGreaterEqual(project.count("VALID_ARCHS = ppc;"), 4)
        self.assertIn("MODULE_NAME = com.apple.driver.AppleCore99NVRAM;", project)

    def test_flash_build_target_is_ppc_only(self):
        project = (
            ROOT
            / FLASH_PATH
            / "AppleFlashNVRAM.pbproj/project.pbxproj"
        ).read_text(encoding="latin-1")
        self.assertIn("VALID_ARCHS = ppc;", project)
        self.assertIn("MODULE_NAME = com.apple.driver.AppleFlashNVRAM;", project)

    def test_flash_concrete_implementations_remain_present(self):
        header = (ROOT / FLASH_PATH / "AppleFlashNVRAM.h").read_text(
            encoding="latin-1"
        )
        self.assertIn("class AppleFlashNVRAMMicronSharp", header)
        self.assertIn("class AppleFlashNVRAMAMD", header)

    def test_manifests_record_identity_preserving_promotion(self):
        for path, tree in (
            ("patches/AppleCore99NVRAM-111.3.1-snow-source.json", CORE_TREE),
            ("patches/AppleFlashNVRAM-105.4.0-snow-source.json", FLASH_TREE),
        ):
            manifest = json.loads((ROOT / path).read_text())
            self.assertEqual(manifest["source_tree_sha"], tree)
            self.assertEqual(manifest["recovered_source_tree_sha"], tree)
            self.assertEqual(manifest["mutation"], "none")


if __name__ == "__main__":
    unittest.main()
