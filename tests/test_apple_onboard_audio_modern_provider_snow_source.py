"""Source/API/build-policy guard for the modern AppleOnboardAudio PPC32 provider."""

import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/AppleOnboardAudio-258.3.1"
DONOR_PATH = "src/releases/10.5.8/AppleOnboardAudio-258.3.1"
ACTIVE = ROOT / ACTIVE_PATH
DONOR = ROOT / DONOR_PATH
PROJECT = "AppleOnboardAudio.xcodeproj/project.pbxproj"
MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-modern-provider-ppc32.json"
PATCH = ROOT / "patches/AppleOnboardAudio-258.3.1-modern-provider-ppc32.patch"
ACCEPTANCE_TREE = "4d23fbded7f7632c92d0a0a943e2e62a8dbf3208"
DONOR_TREE = "88fd23eb2748bfbdd0899d62fc01358f627c56a7"
TARGET_ID = "F5A720E803FD6B9501CD2541"
SOURCE_PHASE_ID = "F5A720E403FD6B9501CD2541"
CONFIGS = (
    "D6F778550A26590C0016CDAB",
    "D6F778560A26590C0016CDAB",
    "D6F778570A26590C0016CDAB",
    "D6F778580A26590C0016CDAB",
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


class ModernAppleOnboardAudioProviderTests(unittest.TestCase):
    def test_acceptance_manifest_and_current_implementation_identity(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_tree_sha"], ACCEPTANCE_TREE)
        self.assertEqual(manifest["baseline_active_tree_sha"], "5d4b3adc66f51e1f36cf311acd3262fbe3cea1e0")
        self.assertEqual(manifest["acceptance_base_powerpc_commit"], "b38592afba786464e1272206b094f10229f83ba5")
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)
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
            cfg = pbx_block(project, ident)
            self.assertIn("MODULE_NAME = com.apple.driver.AppleOnboardAudio;", cfg)
            self.assertIn("PRODUCT_NAME = AppleOnboardAudio;", cfg)
            self.assertEqual(cfg.count("VALID_ARCHS = ppc;"), 1)
            self.assertIn("name = " + name + ";", cfg)
        patch = PATCH.read_text(encoding="utf-8")
        self.assertEqual(patch.count("+\t\t\t\tVALID_ARCHS = ppc;"), 4)
        removed = [
            line for line in patch.splitlines()
            if line.startswith("-") and not line.startswith("---")
        ]
        self.assertEqual(removed, [])

    def test_provider_source_phase_is_exact_and_architecture_neutral(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        phase = exact_block(
            project, "\t\t" + SOURCE_PHASE_ID + " /* Sources */ = {"
        )
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        expected = manifest["accepted_target"]["source_files"]
        self.assertEqual(len(expected), 30)
        self.assertEqual(phase.count(" in Sources */"), 30)
        for path in expected:
            self.assertTrue((ACTIVE / path).is_file(), path)
            self.assertIn(Path(path).name + " in Sources", phase)
        combined = "\n".join(
            (ACTIVE / path).read_text(encoding="latin-1") for path in expected
        )
        for token in (
            "__ppc__", "__i386__", "__x86_64__", "TARGET_CPU", "__LP64__",
            "ApplePMU", "AppleCUDA", "registerForPMUInterrupts",
            "sendMiscCommand", "deRegisterClient",
        ):
            self.assertNotIn(token, combined)
        for plugin_class in (
            "AppleOnyxAudio", "AppleToonieAudio", "AppleTAS3004Audio",
            "AppleTopazAudio", "AppleIOI2CAudioCodec",
        ):
            self.assertNotIn(plugin_class, combined)

    def test_provider_personality_and_core_runtime_bundle_contract(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        target = pbx_block(project, TARGET_ID)
        self.assertIn("<string>AppleOnboardAudio</string>", target)
        self.assertIn("<key>IOProviderClass</key>", target)
        self.assertIn("<string>AppleMacIODevice</string>", target)
        self.assertIn("<key>IONameMatch</key>", target)
        self.assertIn("<string>AOAbase</string>", target)
        for bundle in (
            "com.apple.driver.AppleDBDMAAudio",
            "com.apple.iokit.IOAudioFamily",
            "com.apple.iokit.IOUSBFamily",
            "com.apple.kernel.iokit",
            "com.apple.kernel.libkern",
            "com.apple.kernel.mach",
        ):
            self.assertIn("<key>" + bundle + "</key>", target)
        header = (
            ACTIVE / "AppleOnboardAudio/AppleOnboardAudio.h"
        ).read_text(encoding="latin-1")
        ioaudio = (
            ROOT / "src/powerpc/IOAudioFamily-183.4.2/IOAudioDevice.h"
        ).read_text(encoding="latin-1")
        macio = (
            ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/platform/AppleMacIODevice.h"
        ).read_text(encoding="latin-1")
        self.assertIn("class AppleOnboardAudio : public IOAudioDevice", header)
        self.assertIn("class IOAudioDevice : public IOService", ioaudio)
        self.assertIn("class AppleMacIODevice : public IOService", macio)
        self.assertTrue(git_object("src/powerpc/IOUSBFamily-424.4.1"))

    def test_platform_contracts_are_represented_and_endian_explicit(self):
        keylargo = "\n".join(
            (ROOT / "src/powerpc/AppleKeyLargo-172.3.1" / name).read_text(
                encoding="latin-1"
            ) for name in ("AppleKeyLargo.cpp", "AppleK2.cpp")
        )
        i2s = (
            ROOT / "src/powerpc/AppleI2S-101.3.1/AppleI2S.cpp"
        ).read_text(encoding="latin-1")
        i2cdefs = (
            ROOT / "src/powerpc/IOI2CFamily-111.0.2/I2CFamily/IOI2CDefs.h"
        ).read_text(encoding="latin-1")
        ppci2c = (
            ROOT / "src/powerpc/AppleI2C-400.0.3/PPCI2CInterface.cpp"
        ).read_text(encoding="latin-1")
        self.assertIn("keyLargo_powerI2S", keylargo)
        self.assertIn('publishResource("AppleI2S", this)', i2s)
        for symbol in (
            "IOI2CReadI2CBus", "IOI2CWriteI2CBus",
            "IOI2CClientRead", "IOI2CClientWrite",
        ):
            self.assertIn(symbol, i2cdefs)
        self.assertIn("PPCI2CInterface::callPlatformFunction", ppci2c)
        self.assertIn(".i2c-mac-io", ppci2c)
        fcr = (
            ACTIVE / "AppleOnboardAudio/PlatformInterfaceFCR_Mapped.cpp"
        ).read_text(encoding="latin-1")
        i2smap = (
            ACTIVE / "AppleOnboardAudio/PlatformInterfaceI2S_Mapped.cpp"
        ).read_text(encoding="latin-1")
        for source in (fcr, i2smap):
            self.assertIn("OSReadLittleInt32", source)
            self.assertIn("OSWriteLittleInt32", source)

    def test_packaging_dependencies_and_unresolved_layouts_are_explicit(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        target = pbx_block(project, TARGET_ID)
        dependency_names = (
            "AppleDBDMAAudio", "AppleOnyxAudio", "AppleTAS3004Audio",
            "AppleToonieAudio", "AppleTopazAudio", "AOAHALPlugin",
            "AppleIOI2CAudioCodec",
        )
        self.assertEqual(target.count("PBXTargetDependency */"), 7)
        for name in dependency_names:
            self.assertIn("/* " + name + " */", project)
        decoded = target.replace("\\n", "\n").replace("\\t", "\t")
        plugin_ids = sorted(set(re.findall(
            r"<key>PluginID</key>\s*<string>([^<]+)</string>", decoded
        )))
        self.assertEqual(plugin_ids, ["????", "Onyx", "TAS", "Toonie", "Topaz"])
        onyx_cpp = (
            ACTIVE / "AppleOnboardAudio/AppleOnyxAudio.cpp"
        ).read_text(encoding="latin-1")
        onyx_h = (
            ACTIVE / "AppleOnboardAudio/AppleOnyxAudio.h"
        ).read_text(encoding="latin-1")
        toonie_cpp = (
            ACTIVE / "AppleOnboardAudio/AppleToonieAudio/AppleToonieAudio.cpp"
        ).read_text(encoding="latin-1")
        toonie_h = (
            ACTIVE / "AppleOnboardAudio/AppleToonieAudio/AppleToonieAudio.h"
        ).read_text(encoding="latin-1")
        for text, class_name in (
            (onyx_cpp + onyx_h, "AppleOnyxAudio"),
            (toonie_cpp + toonie_h, "AppleToonieAudio"),
        ):
            self.assertNotIn("class " + class_name, text)
            self.assertNotIn(class_name + "::", text)
            self.assertNotIn("OSDefineMetaClass", text)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertIn("full hardware-plugin runtime coverage incomplete", manifest["acceptance_class"])
        for name in ("AppleOnyxAudio", "AppleToonieAudio", "AppleIOI2CAudioCodec"):
            self.assertIn(name, manifest["incomplete_runtime_boundaries"])


if __name__ == "__main__":
    unittest.main()
