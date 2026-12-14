"""Regression guards for the non-active Snow ApplePMU KEXT target candidate."""

import json
import plistlib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "historical/reconstructions/ApplePMU-snow-adapter"
PLIST = CANDIDATE / "Info-ApplePMU.plist"
PROJECT = CANDIDATE / "ApplePMU.xcodeproj/project.pbxproj"

EXPECTED_SOURCES = {
    "pmu.cpp",
    "ApplePMUUserClient.cpp",
    "IOPMURTCController.cpp",
    "IOPMUPwrController.cpp",
    "IOPMUPowerSource.cpp",
}

EXPECTED_LIBRARIES = {
    "com.apple.kernel.6.0": "7.9.9",
    "com.apple.kpi.iokit": "8.0.0",
    "com.apple.kpi.libkern": "8.0.0",
    "com.apple.kpi.mach": "8.0.0",
    "com.apple.kpi.private": "8.0",
}


class ApplePMUBuildTargetCandidateTests(unittest.TestCase):
    def test_bundle_identity_matches_pinned_applepmu_runtime(self):
        with PLIST.open("rb") as handle:
            plist = plistlib.load(handle)

        self.assertEqual(plist["CFBundleIdentifier"], "com.apple.driver.ApplePMU")
        self.assertEqual(plist["CFBundleExecutable"], "ApplePMU")
        self.assertEqual(plist["CFBundleVersion"], "2.5.6d2")
        self.assertEqual(plist["CFBundleShortVersionString"], "2.5.6")
        self.assertEqual(plist["CFBundlePackageType"], "KEXT")
        self.assertEqual(plist["OSBundleRequired"], "Root")

        personality = plist["IOKitPersonalities"]["ApplePMU"]
        self.assertEqual(personality["CFBundleIdentifier"], "com.apple.driver.ApplePMU")
        self.assertEqual(personality["IOClass"], "ApplePMU")
        self.assertEqual(personality["IOProviderClass"], "AppleVIADevice")
        self.assertEqual(personality["IONameMatch"], "pmu")

    def test_bundle_dependencies_are_bounded_to_provider_side_kpis(self):
        with PLIST.open("rb") as handle:
            plist = plistlib.load(handle)

        self.assertEqual(plist["OSBundleLibraries"], EXPECTED_LIBRARIES)
        self.assertNotIn("com.apple.iokit.IOADBFamily", plist["OSBundleLibraries"])

    def test_kernel6_and_private_kpi_cover_direct_provider_symbols(self):
        system60 = (
            ROOT / "src/powerpc/xnu-1504.15.3/config/System6.0.ppc.exports"
        ).read_text(encoding="latin-1")
        iokit = (
            ROOT / "src/powerpc/xnu-1504.15.3/config/IOKit.exports"
        ).read_text(encoding="latin-1")
        private = (
            ROOT / "src/powerpc/xnu-1504.15.3/config/Private.exports"
        ).read_text(encoding="latin-1")
        makefile = (
            ROOT / "src/powerpc/xnu-1504.15.3/config/Makefile"
        ).read_text(encoding="latin-1")

        self.assertIn(
            "else ifeq ($(ARCH_CONFIG),PPC)\nSUPPORT_SYSTEM60_KEXT\t= 1",
            makefile,
        )
        self.assertIn("_PE_read_write_time_of_day", system60)
        self.assertIn("_PE_write_IIC", system60)
        self.assertIn("__ZN9IOService11getPlatformEv", iokit)
        self.assertIn("__ZN16IOPlatformExpert*", private)

        controller = (
            CANDIDATE / "IOPMUPwrController.cpp"
        ).read_text(encoding="latin-1")
        provider = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")
        self.assertIn("IOPlatformExpert::getPlatform()", controller)
        self.assertIn("numBatteriesSupported()", controller)
        self.assertIn("PE_read_write_time_of_day =", provider)
        self.assertIn("PE_write_IIC =", provider)

        with PLIST.open("rb") as handle:
            plist = plistlib.load(handle)
        libraries = plist["OSBundleLibraries"]
        self.assertEqual(libraries["com.apple.kernel.6.0"], "7.9.9")
        self.assertEqual(libraries["com.apple.kpi.private"], "8.0")
        self.assertNotIn("com.apple.kpi.unsupported", libraries)

    def test_target_is_powerpc_only_and_uses_apple_kext_build_pattern(self):
        project = PROJECT.read_text(encoding="utf-8")

        self.assertIn('productType = "com.apple.product-type.kernel-extension";', project)
        self.assertGreaterEqual(project.count("ARCHS = ppc;"), 3)
        self.assertGreaterEqual(project.count("VALID_ARCHS = ppc;"), 3)
        self.assertGreaterEqual(project.count("GCC_PREPROCESSOR_DEFINITIONS = _BIG_ENDIAN;"), 3)
        self.assertGreaterEqual(project.count("KERNEL_MODULE = YES;"), 3)
        self.assertGreaterEqual(project.count("MODULE_IOKIT = YES;"), 3)
        self.assertGreaterEqual(
            project.count("MODULE_NAME = com.apple.driver.ApplePMU;"),
            3,
        )
        self.assertGreaterEqual(project.count("MODULE_VERSION = 2.5.6d2;"), 3)
        self.assertIn('INFOPLIST_FILE = "Info-ApplePMU.plist";', project)
        self.assertIn("KEXTPreprocess", project)
        self.assertIn("KEXTPostprocess", project)

        for forbidden_arch in ("i386", "x86_64", "arm64"):
            self.assertNotIn(forbidden_arch, project)

    def test_source_phase_contains_only_later_provider_components(self):
        project = PROJECT.read_text(encoding="utf-8")
        start = project.index("/* Begin PBXSourcesBuildPhase section */")
        end = project.index("/* End PBXSourcesBuildPhase section */", start)
        source_phase = project[start:end]

        names = set(re.findall(r"/\* ([^*]+\.cpp) in Sources \*/", source_phase))
        self.assertEqual(names, EXPECTED_SOURCES)

        for excluded in ("IOPMUADBController.cpp", "IOPMUNVRAMController.cpp"):
            self.assertNotIn(excluded, project)

    def test_command_enum_keeps_compilable_0x8f_separator(self):
        misc = (CANDIDATE / "pmumisc.h").read_text(encoding="latin-1")

        self.assertIn("kPMUpowerUpEvents\t= 0x8F,", misc)
        self.assertNotIn(
            "kPMUpowerUpEvents\t= 0x8F\n\n    kPMUsoundSet",
            misc,
        )

    def test_manifest_preserves_non_active_boundary_and_authority(self):
        manifest = json.loads((CANDIDATE / "SOURCE.json").read_text())
        status = manifest["status"]
        self.assertFalse(status["active_provider"])
        self.assertFalse(status["under_src_powerpc"])
        self.assertFalse(status["build_input"])
        self.assertFalse(status["compilation_claimed"])
        self.assertFalse(status["runtime_claimed"])
        self.assertFalse(status["hardware_claimed"])

        preflight = manifest["compile_preflight"]
        self.assertIn("source-level preflight only", preflight["status"])
        self.assertIn(
            "actual PowerPC compiler/linker validation remains unclaimed",
            preflight["boundary"],
        )

        build = manifest["build_target_candidate"]
        self.assertIn("non-active", build["status"])
        self.assertEqual(build["product"], "ApplePMU.kext")
        self.assertEqual(build["bundle_id"], "com.apple.driver.ApplePMU")
        self.assertEqual(build["version"], "2.5.6d2")
        self.assertEqual(set(build["source_phase"]), EXPECTED_SOURCES)
        self.assertEqual(
            set(build["deliberately_excluded"]),
            {"IOPMUADBController.cpp", "IOPMUNVRAMController.cpp"},
        )

        keylargo = build["build_pattern_authority"]["AppleKeyLargo"]
        self.assertEqual(
            keylargo["project_blob"],
            "418232657055b06e33ba5fc207b75e9d374fc1d5",
        )
        applecuda = build["build_pattern_authority"]["AppleCuda"]
        self.assertEqual(
            applecuda["project_blob"],
            "ee4f90fe118f90cfdcd74bb9d8140e998e081706",
        )

    def test_scheduled_power_on_is_source_closed_but_build_unverified(self):
        manifest = json.loads((CANDIDATE / "SOURCE.json").read_text())
        unresolved = manifest["build_target_candidate"]["unresolved"]

        self.assertNotIn(
            "scheduled power-on/startup-timer PMU wire mapping",
            unresolved,
        )
        self.assertIn("PowerPC toolchain compile/link validation", unresolved)
        self.assertIn("load/runtime/hardware validation", unresolved)

        provider_unresolved = manifest["provider_component_split"][
            "unresolved_provider_side"
        ]
        self.assertEqual(provider_unresolved, [])

        provider = (CANDIDATE / "pmu.cpp").read_text(encoding="latin-1")
        misc = (CANDIDATE / "pmumisc.h").read_text(encoding="latin-1")
        self.assertIn("kIOPMSettingAutoPowerSecondsKey", provider)
        self.assertIn("setPowerOnTime(UInt32 secondsFromNow)", provider)
        self.assertIn("kPMUstartupTimer", misc)
        self.assertIn("= 0x8E", misc)

        startup = manifest["scheduled_power_on_reconstruction"]
        self.assertIn("selector 0x00", startup["wire_set"])
        self.assertIn("selector 0x02", startup["wire_disable"])



if __name__ == "__main__":
    unittest.main()
