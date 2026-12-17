"""Source/dependency guard for the Apple02Audio PPC32 provider target."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/AppleOnboardAudio-258.3.1"
DONOR_PATH = "src/releases/10.5.8/AppleOnboardAudio-258.3.1"
ACTIVE = ROOT / ACTIVE_PATH
DONOR = ROOT / DONOR_PATH
PROJECT = "AppleOnboardAudio.xcodeproj/project.pbxproj"
MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-apple02audio-provider-ppc32.json"
HAL_MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-aoa-hal-plugin-ppc.json"
ACTIVE_TREE = "7d5f6e70ea877aacf897614a8fd664bcca8faf48"
DONOR_TREE = "88fd23eb2748bfbdd0899d62fc01358f627c56a7"

CONFIGS = (
    "D6F7782D0A26590C0016CDAB",
    "D6F7782E0A26590C0016CDAB",
    "D6F7782F0A26590C0016CDAB",
    "D6F778300A26590C0016CDAB",
)
SOURCE_PATHS = (
    "AppleLegacyAudio/Apple02Audio.cpp",
    "AppleLegacyAudio/AudioDeviceTreeParser.cpp",
    "AppleLegacyAudio/AudioHardwareDetect.cpp",
    "AppleLegacyAudio/AudioHardwareOutput.cpp",
    "AppleLegacyAudio/AudioHardwareInput.cpp",
    "AppleLegacyAudio/AudioHardwareMux.cpp",
    "AppleLegacyAudio/AudioHardwarePower.cpp",
)
SOURCE_DISPLAY_NAMES = (
    "Apple02Audio.cpp",
    "AudioDeviceTreeParser.cpp",
    "AudioHardwareDetect.cpp",
    "AudioHardwareOutput.cpp",
    "AppleHardwareInput.cpp",
    "AudioHardwareMux.cpp",
    "AudioHardwarePower.cpp",
)
DEPENDENCIES = {
    "018F9565FFDDC86711CA29EB": "Apple02DBDMAAudio",
    "09D5B60BFFDDF3C011CA29EB": "AppleBurgundyAudio",
    "F6AB505E0188EA8C01CE1665": "AppleDACAAudio",
    "03254984FFDDCE9111CA29EB": "AppleScreamerAudio",
    "F6635A26017C7E0C01CE1665": "AppleTexasAudio",
    "AD440DAF017FA6A304CE15E3": "AppleTexas2Audio",
    "4D7DA6D10467005F00CD2599": "AOAHALPlugin",
}
BUNDLE_LIBRARIES = (
    "com.apple.driver.Apple02DBDMAAudio",
    "com.apple.iokit.IOAudioFamily",
    "com.apple.iokit.IOUSBFamily",
    "com.apple.kernel.iokit",
    "com.apple.kernel.libkern",
    "com.apple.kernel.mach",
)


def git_output(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    )


def git_object(path):
    return git_output("rev-parse", "HEAD:" + path).strip()


def tree_blobs(path):
    result = {}
    for line in git_output("ls-tree", "-r", "HEAD:" + path).splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[name] = (mode, sha)
    return result


def tree_blobs_at(treeish):
    output = subprocess.check_output(
        ["git", "ls-tree", "-r", treeish],
        cwd=str(ROOT), universal_newlines=True,
    )
    result = {}
    for line in output.splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[name] = (mode, sha)
    return result


def pbx_block(source, ident):
    marker = "\t\t" + ident + " /* "
    start = source.index(marker)
    end = source.index("\n\t\t};", start)
    return source[start:end]


def exact_block(source, marker):
    start = source.index(marker)
    end = source.index("\n\t\t};", start)
    return source[start:end]


class Apple02AudioProviderTests(unittest.TestCase):
    def test_active_tree_has_project_only_delta_and_manifest_is_current(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)
        self.assertEqual(manifest["source_tree_sha"], ACTIVE_TREE)
        self.assertEqual(manifest["baseline_active_tree_sha"], "d206c601e7c8726350d4914de8d0507115400470")
        self.assertEqual(manifest["acceptance_base_powerpc_commit"], "f61843ac2482d5eee288d946a160283fc00c9a30")
        active = tree_blobs_at(ACCEPTANCE_TREE)
        donor = tree_blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))
        changed = {path for path in active if active[path] != donor[path]}
        self.assertEqual(changed, {PROJECT})
        for path in active:
            if path.endswith((".c", ".cpp", ".h", ".m", ".mm", ".s", ".S")):
                self.assertEqual(active[path], donor[path], path)

    def test_provider_configs_and_incremental_patch_are_ppc32_only(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for ident, name in zip(CONFIGS, ("Debug", "Debug_KPrintf", "Release", "Default")):
            block = pbx_block(project, ident)
            self.assertIn("MODULE_NAME = com.apple.driver.Apple02Audio;", block)
            self.assertIn("PRODUCT_NAME = Apple02Audio;", block)
            self.assertEqual(block.count("VALID_ARCHS = ppc;"), 1)
            self.assertIn("name = " + name + ";", block)
        patch = (ROOT / "patches/AppleOnboardAudio-258.3.1-apple02audio-provider-ppc32.patch").read_text()
        self.assertEqual(patch.count("+\t\t\t\tVALID_ARCHS = ppc;"), 4)
        removed = [
            line for line in patch.splitlines()
            if line.startswith("-") and not line.startswith("---")
        ]
        self.assertEqual(removed, [])

    def test_provider_source_phase_is_exact_and_all_sources_exist(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        phase = exact_block(
            project, "\t\t089C1676FE841209C02AAC07 /* Sources */ = {"
        )
        self.assertEqual(phase.count(" in Sources */"), 7)
        for name in SOURCE_DISPLAY_NAMES:
            self.assertIn(name + " in Sources", phase)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(
            manifest["accepted_target"]["source_files"], list(SOURCE_PATHS)
        )
        for path in SOURCE_PATHS:
            self.assertTrue((ACTIVE / path).is_file(), path)

    def test_pbx_dependency_graph_is_exact_and_hal_is_accepted(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        target = pbx_block(project, "089C1673FE841209C02AAC07")
        self.assertEqual(target.count("PBXTargetDependency */"), 7)
        for ident, name in DEPENDENCIES.items():
            self.assertIn(ident + " /* PBXTargetDependency */", target)
            dep = exact_block(
                project, "\t\t" + ident + " /* PBXTargetDependency */ = {"
            )
            self.assertIn("/* " + name + " */;", dep)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(
            sorted(manifest["accepted_target"]["pbx_dependencies"]),
            sorted(DEPENDENCIES.values()),
        )
        hal = json.loads(HAL_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(
            hal["acceptance_class"], "Snow SDK-bound source/build target"
        )

    def test_embedded_kext_libraries_are_the_actual_six_dependencies(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        target = pbx_block(project, "089C1673FE841209C02AAC07")
        start = target.index("<key>OSBundleLibraries</key>")
        end = target.index("</dict>", start)
        libraries = target[start:end]
        self.assertEqual(libraries.count("<key>"), 7)  # outer OSBundleLibraries key + six bundle keys
        for bundle in BUNDLE_LIBRARIES:
            self.assertIn("<key>" + bundle + "</key>", libraries)
        for stale in (
            "com.apple.iokit.IONDRVSupport",
            "com.apple.iokit.IOGraphicsFamily",
            "com.apple.iokit.IOUSBUserClient",
            "com.apple.iokit.IOPCIFamily",
        ):
            self.assertNotIn(stale, libraries)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(
            manifest["embedded_osbundle_libraries"], list(BUNDLE_LIBRARIES)
        )
        self.assertEqual(
            git_object("src/powerpc/IOAudioFamily-183.4.2"),
            "b23ef16b002fa691a6ddaafee7e01cd88bb754d8",
        )
        self.assertTrue(git_object("src/powerpc/IOUSBFamily-424.4.1"))
        self.assertTrue(git_object("src/powerpc/xnu-1504.15.3"))

    def test_ioaudio_superclass_and_platform_provider_edges_are_represented(self):
        provider = (ACTIVE / "AppleLegacyAudio/Apple02Audio.cpp").read_text(
            encoding="latin-1"
        )
        ioaudio = (
            ROOT / "src/powerpc/IOAudioFamily-183.4.2/IOAudioDevice.h"
        ).read_text(encoding="latin-1")
        keylargo = "\n".join(
            (ROOT / "src/powerpc/AppleKeyLargo-172.3.1" / name).read_text(
                encoding="latin-1"
            )
            for name in ("AppleKeyLargo.cpp", "AppleK2.cpp")
        )
        heathrow = (
            ROOT / "src/powerpc/AppleHeathrow-122.0.3/Heathrow.cpp"
        ).read_text(encoding="latin-1")
        mux = (ACTIVE / "AppleLegacyAudio/AudioHardwareMux.cpp").read_text(
            encoding="latin-1"
        )
        power = (ACTIVE / "AppleLegacyAudio/AudioHardwarePower.cpp").read_text(
            encoding="latin-1"
        )
        self.assertIn("OSDefineMetaClassAndAbstractStructors(Apple02Audio, IOAudioDevice)", provider)
        self.assertIn("class IOAudioDevice : public IOService", ioaudio)
        self.assertIn("keyLargo_writeRegUInt8", power)
        self.assertIn("keyLargo_writeRegUInt8", keylargo)
        for selector in ("heathrow_safeReadRegUInt8", "heathrow_writeRegUInt8"):
            self.assertIn(selector, mux)
            self.assertIn(selector, heathrow)
        self.assertIn("heathrow_safeWriteRegUInt32", power)
        self.assertIn("heathrow_safeWriteRegUInt32", heathrow)
        self.assertIn(
            'setProperty (kIOAudioEngineCoreAudioPlugInKey, "IOAudioFamily.kext/Contents/PlugIns/AOAHALPlugin.bundle")',
            provider,
        )

    def test_compiled_provider_sources_do_not_cross_the_unresolved_pmu_cuda_boundary(self):
        combined = "\n".join(
            (ACTIVE / path).read_text(encoding="latin-1")
            for path in SOURCE_PATHS
        )
        for token in (
            "ApplePMU", "AppleCUDA", "registerForPMUInterrupts",
            "sendMiscCommand", "deRegisterClient",
        ):
            self.assertNotIn(token, combined)


if __name__ == "__main__":
    unittest.main()
