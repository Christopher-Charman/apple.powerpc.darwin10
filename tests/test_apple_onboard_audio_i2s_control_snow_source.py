"""Source/API guard for the accepted AudioI2SControl PowerPC target."""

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
KEYLARGO = ROOT / "src/powerpc/AppleKeyLargo-172.3.1"
IOSERVICE = ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/IOService.h"
MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-audio-i2s-control-ppc.json"
BASELINE_COMMIT = "27455f4adbd0caa67b5d95543e3992857765dfda"
ACCEPTANCE_TREE = "843351543f720c81c61f272783babc472328f53c"
DONOR_TREE = "88fd23eb2748bfbdd0899d62fc01358f627c56a7"

CONFIGS = (
    "D6F7780F0A26590C0016CDAB",
    "D6F778100A26590C0016CDAB",
    "D6F778110A26590C0016CDAB",
    "D6F778120A26590C0016CDAB",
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


def config_block(project, ident):
    marker = "\t\t" + ident + " /* "
    start = project.index(marker)
    end = project.index("\n\t\t};", start)
    return project[start:end]


class AudioI2SControlPromotionTests(unittest.TestCase):
    def test_active_tree_and_implementation_identity(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_tree_sha"], ACCEPTANCE_TREE)
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)
        active = tree_blobs(ACTIVE_PATH)
        donor = tree_blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))
        changed = {name for name in active if active[name] != donor[name]}
        self.assertEqual(changed, {PROJECT} | SOURCE_GAP_FILES)
        for name in active:
            if name.endswith((".c", ".cpp", ".h", ".s", ".S")) and name not in SOURCE_GAP_FILES:
                self.assertEqual(active[name], donor[name], name)

    def test_incremental_patch_is_exactly_four_ppc_constraints(self):
        current = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        baseline = (DONOR / PROJECT).read_text(encoding="latin-1")
        for ident in (
            "D6F778370A26590C0016CDAB",
            "D6F778380A26590C0016CDAB",
            "D6F778390A26590C0016CDAB",
            "D6F7783A0A26590C0016CDAB",
        ):
            marker = "\t\t" + ident + " /* "
            start = baseline.index(marker)
            end = baseline.index("\n\t\t};", start)
            block = baseline[start:end]
            needle = "\t\t\t\tPRODUCT_NAME = AppleDBDMAAudio;"
            self.assertEqual(block.count(needle), 1)
            self.assertNotIn("VALID_ARCHS =", block)
            block = block.replace(
                needle, needle + "\n\t\t\t\tVALID_ARCHS = ppc;"
            )
            baseline = baseline[:start] + block + baseline[end:]
        expected = baseline
        for ident in CONFIGS:
            marker = "\t\t" + ident + " /* "
            start = expected.index(marker)
            end = expected.index("\n\t\t};", start)
            block = expected[start:end]
            needle = "\t\t\t\tPRODUCT_NAME = AudioI2SControl;"
            self.assertEqual(block.count(needle), 1)
            self.assertNotIn("VALID_ARCHS =", block)
            block = block.replace(
                needle, needle + "\n\t\t\t\tVALID_ARCHS = ppc;"
            )
            expected = expected[:start] + block + expected[end:]
        for ident in CONFIGS:
            block = config_block(current, ident)
            self.assertIn("VALID_ARCHS = ppc;", block)
        patch = ROOT / "patches/AppleOnboardAudio-258.3.1-audio-i2s-control-ppc.patch"
        expected_patch = "".join(difflib.unified_diff(
            baseline.splitlines(keepends=True),
            expected.splitlines(keepends=True),
            fromfile="a/" + ACTIVE_PATH + "/" + PROJECT,
            tofile="b/" + ACTIVE_PATH + "/" + PROJECT,
        ))
        self.assertEqual(patch.read_text(encoding="utf-8"), expected_patch)

    def test_target_is_ppc_constrained_and_dependency_free(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for ident in CONFIGS:
            block = config_block(project, ident)
            self.assertIn("MODULE_NAME = com.apple.driver.AudioI2SControl;", block)
            self.assertIn("PRODUCT_NAME = AudioI2SControl;", block)
            self.assertEqual(block.count("VALID_ARCHS = ppc;"), 1)
        start = project.index("F6D4F701031C193801CD2599 /* AudioI2SControl */ = {")
        end = project.index("\n\t\t};", start)
        target = project[start:end]
        dep_start = target.index("dependencies = (")
        dep_end = target.index(");", dep_start)
        self.assertEqual(target[dep_start:dep_end].strip(), "dependencies = (")
        self.assertIn("F6D4F6FD031C193801CD2599 /* Sources */", target)
        phase_start = project.index("F6D4F6FD031C193801CD2599 /* Sources */ = {")
        phase_end = project.index("\n\t\t};", phase_start)
        phase = project[phase_start:phase_end]
        self.assertEqual(phase.count(" in Sources */"), 1)
        self.assertIn("AudioI2SControl.cpp in Sources", phase)

    def test_keylargo_platform_function_contract_is_represented(self):
        source = (
            ACTIVE / "AppleLegacyAudio/AudioI2SControl.cpp"
        ).read_text(encoding="latin-1")
        keylargo = "\n".join(
            (KEYLARGO / name).read_text(encoding="latin-1")
            for name in ("AppleKeyLargo.cpp", "AppleK2.cpp")
        )
        for symbol in (
            "keyLargo_powerI2S",
            "keyLargo_safeWriteRegUInt32",
            "keyLargo_safeReadRegUInt32",
        ):
            self.assertIn(symbol, source)
            self.assertIn(symbol, keylargo)
        service = IOSERVICE.read_text(encoding="latin-1")
        for symbol in ("waitForService", "serviceMatching", "callPlatformFunction"):
            self.assertIn(symbol, service)
            self.assertIn(symbol, source)
        self.assertIn("OSReadLittleInt32", source)
        self.assertIn("OSWriteLittleInt32", source)

    def test_apple02audio_is_header_boundary_not_accepted_target(self):
        header = (
            ACTIVE / "AppleLegacyAudio/AudioI2SControl.h"
        ).read_text(encoding="latin-1")
        self.assertIn('#include "Apple02Audio.h"', header)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertIn("Apple02Audio KEXT", manifest["unaccepted_targets"])
        self.assertEqual(manifest["accepted_target"]["project_dependencies"], [])


if __name__ == "__main__":
    unittest.main()
