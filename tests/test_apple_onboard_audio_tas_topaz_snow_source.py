"""Source/build guard for AppleTAS3004Audio and AppleTopazAudio PPC32 plug-ins."""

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
MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-tas-topaz-ppc32.json"
PATCH = ROOT / "patches/AppleOnboardAudio-258.3.1-tas-topaz-ppc32.patch"
ACCEPTANCE_TREE = "5d4b3adc66f51e1f36cf311acd3262fbe3cea1e0"
DONOR_TREE = "88fd23eb2748bfbdd0899d62fc01358f627c56a7"

TARGETS = {
    "AppleTAS3004Audio": {
        "target_id": "4DE28EFA04055CA300CD2599",
        "source_phase": "4DE28EF604055CA300CD2599",
        "configs": (
            "D6F778410A26590C0016CDAB",
            "D6F778420A26590C0016CDAB",
            "D6F778430A26590C0016CDAB",
            "D6F778440A26590C0016CDAB",
        ),
        "sources": ("AppleTAS3004Audio.cpp",),
    },
    "AppleTopazAudio": {
        "target_id": "4DE28F0204055CAF00CD2599",
        "source_phase": "4DE28EFE04055CAF00CD2599",
        "configs": (
            "D6F7784B0A26590C0016CDAB",
            "D6F7784C0A26590C0016CDAB",
            "D6F7784D0A26590C0016CDAB",
            "D6F7784E0A26590C0016CDAB",
        ),
        "sources": (
            "AppleTopazAudio.cpp",
            "AppleTopazPluginFactory.cpp",
            "AppleTopazPlugin.cpp",
            "AppleTopazPluginCS8420.cpp",
            "AppleTopazPluginCS8406.cpp",
            "AppleTopazPluginCS8416.cpp",
        ),
    },
}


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


class TASTopazPromotionTests(unittest.TestCase):
    def test_acceptance_manifest_and_donor_implementation_identity(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_tree_sha"], ACCEPTANCE_TREE)
        self.assertEqual(manifest["baseline_active_tree_sha"], "7d5f6e70ea877aacf897614a8fd664bcca8faf48")
        self.assertEqual(manifest["acceptance_base_powerpc_commit"], "9c81e38d3590024af4f4d5ee5429b557ee7e9244")
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)
        active = tree_blobs_at(ACCEPTANCE_TREE)
        donor = tree_blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))
        self.assertEqual({p for p in active if active[p] != donor[p]}, {PROJECT})
        for path in active:
            if path.endswith((".c", ".cpp", ".h", ".m", ".mm", ".s", ".S")):
                self.assertEqual(active[path], donor[path], path)

    def test_incremental_patch_is_exactly_eight_ppc_additions(self):
        patch = PATCH.read_text(encoding="utf-8")
        self.assertEqual(patch.count("+\t\t\t\tVALID_ARCHS = ppc;"), 8)
        removed = [
            line for line in patch.splitlines()
            if line.startswith("-") and not line.startswith("---")
        ]
        self.assertEqual(removed, [])

    def test_targets_are_ppc_provider_bound_and_dependency_free(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for name, meta in TARGETS.items():
            target = pbx_block(project, meta["target_id"])
            dep_start = target.index("dependencies = (")
            dep_end = target.index(");", dep_start)
            self.assertEqual(target[dep_start:dep_end].strip(), "dependencies = (")
            self.assertIn("<string>" + name + "</string>", target)
            self.assertIn("<key>IOProviderClass</key>", target)
            self.assertIn("<string>AppleOnboardAudio</string>", target)
            for bundle in (
                "com.apple.driver.AppleOnboardAudio",
                "com.apple.iokit.IOAudioFamily",
                "com.apple.kernel.iokit",
                "com.apple.kernel.libkern",
                "com.apple.kernel.mach",
            ):
                self.assertIn("<key>" + bundle + "</key>", target)
            for ident, cfg_name in zip(
                meta["configs"], ("Debug", "Debug_KPrintf", "Release", "Default")
            ):
                cfg = pbx_block(project, ident)
                self.assertIn("PRODUCT_NAME = " + name + ";", cfg)
                self.assertEqual(cfg.count("VALID_ARCHS = ppc;"), 1)
                self.assertIn("name = " + cfg_name + ";", cfg)

    def test_source_phases_are_complete_and_architecture_neutral(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for name, meta in TARGETS.items():
            phase = exact_block(
                project, "\t\t" + meta["source_phase"] + " /* Sources */ = {"
            )
            self.assertEqual(phase.count(" in Sources */"), len(meta["sources"]))
            for source_name in meta["sources"]:
                self.assertIn(source_name + " in Sources", phase)
        source_paths = (
            ACTIVE / "AppleOnboardAudio/AppleTAS3004Audio.cpp",
            ACTIVE / "AppleOnboardAudio/AppleTopazAudio.cpp",
            ACTIVE / "AppleOnboardAudio/AppleTopazPlugin/AppleTopazPluginFactory.cpp",
            ACTIVE / "AppleOnboardAudio/AppleTopazPlugin/AppleTopazPlugin.cpp",
            ACTIVE / "AppleOnboardAudio/AppleTopazPlugin/AppleTopazPluginCS8420/AppleTopazPluginCS8420.cpp",
            ACTIVE / "AppleOnboardAudio/AppleTopazPlugin/AppleTopazPluginCS8406/AppleTopazPluginCS8406.cpp",
            ACTIVE / "AppleOnboardAudio/AppleTopazPlugin/AppleTopazPluginCS8416/AppleTopazPluginCS8416.cpp",
        )
        combined = "\n".join(p.read_text(encoding="latin-1") for p in source_paths)
        for token in ("__ppc__", "__i386__", "__x86_64__", "TARGET_CPU", "__LP64__"):
            self.assertNotIn(token, combined)

    def test_internal_superclass_and_snow_registry_contracts_are_present(self):
        common = (
            ACTIVE / "AppleOnboardAudio/AudioHardwareObjectInterface.h"
        ).read_text(encoding="latin-1")
        tas = (
            ACTIVE / "AppleOnboardAudio/AppleTAS3004Audio.h"
        ).read_text(encoding="latin-1")
        topaz = (
            ACTIVE / "AppleOnboardAudio/AppleTopazAudio.h"
        ).read_text(encoding="latin-1")
        registry = (
            ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/IORegistryEntry.h"
        ).read_text(encoding="latin-1")
        self.assertIn("class AudioHardwareObjectInterface : public IOService", common)
        self.assertIn("class AppleTAS3004Audio : public AudioHardwareObjectInterface", tas)
        self.assertIn("class AppleTopazAudio : public AudioHardwareObjectInterface", topaz)
        self.assertIn("getChildIterator", registry)
        tas_source = (
            ACTIVE / "AppleOnboardAudio/AppleTAS3004Audio.cpp"
        ).read_text(encoding="latin-1")
        self.assertIn("getChildIterator", tas_source)
        for header in (
            "IOInterruptEventSource.h", "IOFilterInterruptEventSource.h",
            "IOWorkLoop.h", "IOCommandGate.h", "IOTimerEventSource.h",
        ):
            self.assertTrue(
                (ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit" / header).is_file(),
                header,
            )

    def test_runtime_provider_and_unresolved_stub_boundaries_are_recorded(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertIn("unresolved modern AppleOnboardAudio", manifest["acceptance_class"])
        self.assertIn("unaccepted modern AppleOnboardAudio", manifest["represented_dependencies"]["AppleOnboardAudio_provider"])
        for name in ("AppleOnyxAudio", "AppleToonieAudio", "AppleIOI2CAudioCodec", "AppleOnboardAudio"):
            self.assertIn(name, manifest["unresolved_targets"])
        self.assertIn("include-only", manifest["unresolved_targets"]["AppleOnyxAudio"])
        self.assertIn("include-only", manifest["unresolved_targets"]["AppleToonieAudio"])


if __name__ == "__main__":
    unittest.main()
