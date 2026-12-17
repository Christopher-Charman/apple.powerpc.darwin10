"""Source/API guard for accepted Screamer/Burgundy PPC32 codec targets."""

import difflib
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
SOURCE_GAP_FILES = {
    "AppleOnboardAudio/AppleOnboardAudioUserClient.h",
    "AppleOnboardAudio/AppleDBDMAClip.c",
}
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-screamer-burgundy-ppc32.json"
ACCEPTANCE_TREE = "396e0c65be580c4ca738b9cf1b6c638ebfd806b5"
DONOR_TREE = "88fd23eb2748bfbdd0899d62fc01358f627c56a7"

PREVIOUS = (
    (("D6F778370A26590C0016CDAB","D6F778380A26590C0016CDAB","D6F778390A26590C0016CDAB","D6F7783A0A26590C0016CDAB"), "AppleDBDMAAudio"),
    (("D6F7780F0A26590C0016CDAB","D6F778100A26590C0016CDAB","D6F778110A26590C0016CDAB","D6F778120A26590C0016CDAB"), "AudioI2SControl"),
    (("D6F7785A0A26590C0016CDAB","D6F7785B0A26590C0016CDAB","D6F7785C0A26590C0016CDAB","D6F7785D0A26590C0016CDAB"), "AudioDeviceTreeUpdater"),
    (("D6F7785F0A26590C0016CDAB","D6F778600A26590C0016CDAB","D6F778610A26590C0016CDAB","D6F778620A26590C0016CDAB"), "AppleDallasDriver"),
    (("D6F778050A26590C0016CDAB","D6F778060A26590C0016CDAB","D6F778070A26590C0016CDAB","D6F778080A26590C0016CDAB"), "Apple02DBDMAAudio"),
    (("D6F778000A26590C0016CDAB","D6F778010A26590C0016CDAB","D6F778020A26590C0016CDAB","D6F778030A26590C0016CDAB"), "libApple02DBDMAAudioFloatLib.a"),
)
SCREAMER = ("D6F778190A26590C0016CDAB","D6F7781A0A26590C0016CDAB","D6F7781B0A26590C0016CDAB","D6F7781C0A26590C0016CDAB")
BURGUNDY = ("D6F7780A0A26590C0016CDAB","D6F7780B0A26590C0016CDAB","D6F7780C0A26590C0016CDAB","D6F7780D0A26590C0016CDAB")

def git_output(*args):
    return subprocess.check_output(["git"] + list(args), cwd=str(ROOT), universal_newlines=True)

def git_object(path):
    return git_output("rev-parse", "HEAD:" + path).strip()

def tree_blobs(path):
    result = {}
    for line in git_output("ls-tree", "-r", "HEAD:" + path).splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob": result[name] = (mode, sha)
    return result

def config_block(project, ident):
    start = project.index("\t\t" + ident + " /* ")
    end = project.index("\n\t\t};", start)
    return project[start:end]

def object_block(project, ident):
    return config_block(project, ident)

def add_ppc(project, ids, product):
    for ident in ids:
        start = project.index("\t\t" + ident + " /* ")
        end = project.index("\n\t\t};", start)
        block = project[start:end]
        needle = "\t\t\t\tPRODUCT_NAME = " + product + ";"
        if block.count(needle) != 1 or "VALID_ARCHS =" in block:
            raise AssertionError("unexpected baseline config " + ident)
        block = block.replace(needle, needle + "\n\t\t\t\tVALID_ARCHS = ppc;")
        project = project[:start] + block + project[end:]
    return project

class ScreamerBurgundyPromotionTests(unittest.TestCase):
    def test_manifest_and_implementation_identity(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_tree_sha"], ACCEPTANCE_TREE)
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)
        active, donor = tree_blobs(ACTIVE_PATH), tree_blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))
        changed = {p for p in active if active[p] != donor[p]}
        self.assertEqual(changed, {PROJECT} | SOURCE_GAP_FILES)
        for path in active:
            if path.endswith((".c",".cpp",".h",".s",".S")) and path not in SOURCE_GAP_FILES:
                self.assertEqual(active[path], donor[path], path)

    def test_incremental_patch_is_exact_codec_delta(self):
        baseline = (DONOR / PROJECT).read_text(encoding="latin-1")
        for ids, product in PREVIOUS: baseline = add_ppc(baseline, ids, product)
        expected = add_ppc(baseline, SCREAMER, "AppleScreamerAudio")
        expected = add_ppc(expected, BURGUNDY, "AppleBurgundyAudio")
        current = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for ident in SCREAMER + BURGUNDY:
            self.assertIn("VALID_ARCHS = ppc;", config_block(current, ident))
        expected_patch = "".join(difflib.unified_diff(
            baseline.splitlines(keepends=True), expected.splitlines(keepends=True),
            fromfile="a/" + ACTIVE_PATH + "/" + PROJECT,
            tofile="b/" + ACTIVE_PATH + "/" + PROJECT))
        patch = ROOT / "patches/AppleOnboardAudio-258.3.1-screamer-burgundy-ppc32.patch"
        self.assertEqual(patch.read_text(encoding="utf-8"), expected_patch)

    def test_targets_are_one_source_zero_dependency_ppc32_bundles(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        cases = (
            ("AppleScreamerAudio","03254978FFDDCCFB11CA29EB","0325497AFFDDCCFB11CA29EB","AppleScreamerAudio.cpp",SCREAMER),
            ("AppleBurgundyAudio","03254995FFDDD25B11CA29EB","03254997FFDDD25B11CA29EB","AppleBurgundyAudio.cpp",BURGUNDY),
        )
        for name, target_id, phase_id, source_name, configs in cases:
            target = object_block(project, target_id)
            dep_start = target.index("dependencies = (")
            dep_end = target.index(");", dep_start)
            self.assertEqual(target[dep_start:dep_end].strip(), "dependencies = (")
            self.assertIn("<key>com.apple.driver.Apple02Audio</key>", target)
            self.assertIn("<key>com.apple.driver.Apple02DBDMAAudio</key>", target)
            marker = "\t\t" + phase_id + " /* Sources */ = {"
            phase_start = project.index(marker)
            phase_end = project.index("\n\t\t};", phase_start)
            phase = project[phase_start:phase_end]
            self.assertEqual(phase.count(" in Sources */"), 1)
            self.assertIn(source_name + " in Sources", phase)
            for ident in configs:
                self.assertEqual(config_block(project, ident).count("VALID_ARCHS = ppc;"), 1)
            manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
            self.assertEqual(manifest["accepted_targets"][name]["abi"], "PPC32 only")

    def test_codec_sources_use_represented_snow_registry_mapping_and_delays(self):
        service = (XNU / "iokit/IOKit/IOService.h").read_text(encoding="latin-1")
        registry = (XNU / "iokit/IOKit/IORegistryEntry.h").read_text(encoding="latin-1")
        iolib = (XNU / "iokit/IOKit/IOLib.h").read_text(encoding="latin-1")
        cases = (
            ("AppleLegacyAudio/AppleScreamerAudio/AppleScreamerAudio.cpp","IOSleep"),
            ("AppleLegacyAudio/AppleBurgundyAudio/AppleBurgundyAudio.cpp","IODelay"),
        )
        for path, delay in cases:
            source = (ACTIVE / path).read_text(encoding="latin-1")
            self.assertIn("mapDeviceMemoryWithIndex", source)
            self.assertIn("mapDeviceMemoryWithIndex", service)
            self.assertIn("childFromPath", source)
            self.assertIn("childFromPath", registry)
            self.assertIn(delay, source)
            self.assertIn(delay, iolib)
            self.assertIn("OSReadLittleInt32", source)
            self.assertIn("OSWriteLittleInt32", source)
            self.assertIn("Apple02DBDMAAudioDMAEngine::kDBDMADeviceIndex", source)

    def test_apple02audio_superclass_is_explicit_runtime_boundary(self):
        base = (ACTIVE / "AppleLegacyAudio/Apple02Audio.h").read_text(encoding="latin-1")
        for header in (
            "AppleLegacyAudio/AppleScreamerAudio/AppleScreamerAudio.h",
            "AppleLegacyAudio/AppleBurgundyAudio/AppleBurgundyAudio.h",
        ):
            source = (ACTIVE / header).read_text(encoding="latin-1")
            self.assertIn("public Apple02Audio", source)
        for symbol in ("init", "free", "probe", "initHardware"):
            self.assertIn(symbol, base)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertIn("runtime provider target remains unaccepted", manifest["snow_dependencies"]["Apple02Audio"])

if __name__ == "__main__": unittest.main()
