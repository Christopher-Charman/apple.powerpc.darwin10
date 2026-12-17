"""Source/API guard for the accepted AppleOnboardAudio DBDMA engine layer."""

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
IOAUDIO = ROOT / "src/powerpc/IOAudioFamily-183.4.2"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-dbdma-ppc.json"
MODERN_PROVIDER_MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-modern-provider-ppc32.json"
ACCEPTANCE_TREE = "227dafa86672fd60bc026047b4dadc4689e791c4"
DONOR_TREE = "88fd23eb2748bfbdd0899d62fc01358f627c56a7"

ENGINE_CONFIGS = (
    "D6F778370A26590C0016CDAB",
    "D6F778380A26590C0016CDAB",
    "D6F778390A26590C0016CDAB",
    "D6F7783A0A26590C0016CDAB",
)
LIB_CONFIGS = (
    "D6F778320A26590C0016CDAB",
    "D6F778330A26590C0016CDAB",
    "D6F778340A26590C0016CDAB",
    "D6F778350A26590C0016CDAB",
)
PROVIDER_CONFIGS = (
    "D6F778550A26590C0016CDAB",
    "D6F778560A26590C0016CDAB",
    "D6F778570A26590C0016CDAB",
    "D6F778580A26590C0016CDAB",
)


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT), universal_newlines=True,
    ).strip()


def tree_blobs(path):
    output = subprocess.check_output(
        ["git", "ls-tree", "-r", "HEAD:" + path],
        cwd=str(ROOT), universal_newlines=True,
    )
    result = {}
    for line in output.splitlines():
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


def config_block(project, ident):
    marker = "\t\t" + ident + " /* "
    start = project.index(marker)
    end = project.index("\n\t\t};", start)
    return project[start:end]


class AppleOnboardAudioDBDMATests(unittest.TestCase):
    def test_active_tree_has_project_only_delta(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_tree_sha"], ACCEPTANCE_TREE)
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)
        active = tree_blobs_at(ACCEPTANCE_TREE)
        donor = tree_blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))
        changed = {name for name in active if active[name] != donor[name]}
        self.assertEqual(changed, {PROJECT})
        for name in active:
            if name.endswith((".c", ".cpp", ".h", ".s", ".S")):
                self.assertEqual(active[name], donor[name], name)

    def test_engine_and_static_library_are_ppc_constrained(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for ident in ENGINE_CONFIGS:
            block = config_block(project, ident)
            self.assertIn("MODULE_NAME = com.apple.driver.AppleDBDMAAudio;", block)
            self.assertIn("PRODUCT_NAME = AppleDBDMAAudio;", block)
            self.assertEqual(block.count("VALID_ARCHS = ppc;"), 1)
        for ident in LIB_CONFIGS:
            block = config_block(project, ident)
            self.assertIn("PRODUCT_NAME = libAppleDBDMAAudioLib.a;", block)
            self.assertEqual(block.count("VALID_ARCHS = ppc;"), 1)

    def test_provider_was_outside_dbdma_acceptance_and_is_now_separate(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for ident in PROVIDER_CONFIGS:
            block = config_block(project, ident)
            self.assertIn("MODULE_NAME = com.apple.driver.AppleOnboardAudio;", block)
            self.assertIn("PRODUCT_NAME = AppleOnboardAudio;", block)
            self.assertEqual(block.count("VALID_ARCHS = ppc;"), 1)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertIn("AppleOnboardAudio", manifest["unaccepted_targets"])
        provider = json.loads(MODERN_PROVIDER_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(provider["accepted_target"]["name"], "AppleOnboardAudio")
        self.assertEqual(provider["accepted_target"]["valid_archs"], ["ppc"])
        self.assertIn("provider implementation/build-policy accepted", provider["acceptance_class"])

    def test_engine_target_depends_only_on_ppc_static_library(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        start = project.index("4DE28F1A0405895500CD2599 /* AppleDBDMAAudio */ = {")
        end = project.index("\n\t\t};", start)
        target = project[start:end]
        self.assertEqual(target.count("PBXTargetDependency"), 1)
        self.assertIn("4DE28F2504058A3800CD2599 /* PBXTargetDependency */", target)
        dep_start = project.index("4DE28F2504058A3800CD2599 /* PBXTargetDependency */ = {")
        dep_end = project.index("\n\t\t};", dep_start)
        dependency = project[dep_start:dep_end]
        self.assertIn("AppleDBDMAAudioLib", dependency)

    def test_snow_ioaudio_engine_retains_donor_override_contract(self):
        engine = (IOAUDIO / "IOAudioEngine.h").read_text(encoding="latin-1")
        donor = (ACTIVE / "AppleOnboardAudio/AppleDBDMAAudio.h").read_text(
            encoding="latin-1"
        )
        for symbol in (
            "initHardware",
            "performAudioEngineStart",
            "performAudioEngineStop",
            "getCurrentSampleFrame",
            "clipOutputSamples",
            "convertInputSamples",
            "resetClipPosition",
            "performFormatChange",
            "stop",
        ):
            self.assertIn(symbol, donor)
            self.assertIn(symbol, engine)
        self.assertIn(
            "performFormatChange(IOAudioStream *audioStream, const IOAudioStreamFormat *newFormat, const IOAudioSampleRate *newSampleRate)",
            engine,
        )

    def test_snow_xnu_retains_dbdma_engine_surface(self):
        dbdma = (XNU / "iokit/IOKit/ppc/IODBDMA.h").read_text(encoding="latin-1")
        source = (ACTIVE / "AppleOnboardAudio/AppleDBDMAAudio.cpp").read_text(
            encoding="latin-1"
        )
        header = (ACTIVE / "AppleOnboardAudio/AppleDBDMAAudio.h").read_text(
            encoding="latin-1"
        )
        for symbol in (
            "IODBDMAChannelRegisters",
            "IODBDMADescriptor",
            "IODBDMAStart",
            "IODBDMAStop",
            "IODBDMAReset",
            "IOGetDBDMAChannelStatus",
            "IOSetDBDMAChannelControl",
            "IOSetDBDMABranchSelect",
        ):
            self.assertIn(symbol, dbdma)
            self.assertTrue(symbol in source or symbol in header, symbol)
        self.assertIn("OSWriteSwapInt32", dbdma)
        self.assertIn("OSReadSwapInt32", dbdma)

    def test_provider_dependency_was_explicit_in_dbdma_acceptance(self):
        source = (ACTIVE / "AppleOnboardAudio/AppleDBDMAAudio.cpp").read_text(
            encoding="latin-1"
        )
        self.assertIn('#include "AppleOnboardAudio.h"', source)
        for call in (
            "ourProvider->formatChangeRequest",
            "ourProvider->getPowerState",
            "ourProvider->doLocalChangeToActiveState",
        ):
            self.assertIn(call, source)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertIn("runtime provider", manifest["unaccepted_targets"]["AppleOnboardAudio"])
        provider = json.loads(MODERN_PROVIDER_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(provider["baseline_active_tree_sha"], "5d4b3adc66f51e1f36cf311acd3262fbe3cea1e0")


if __name__ == "__main__":
    unittest.main()
