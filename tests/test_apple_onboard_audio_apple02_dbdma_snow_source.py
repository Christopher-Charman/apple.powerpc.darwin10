"""Source/API guard for the accepted legacy Apple02DBDMAAudio PPC32 pair."""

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
IOAUDIO = ROOT / "src/powerpc/IOAudioFamily-183.4.2/IOAudioEngine.h"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-apple02-dbdma-ppc32.json"
ACCEPTANCE_TREE = "3c249de2277f500f8d960a9a6fc1fcfeff4b1469"
DONOR_TREE = "88fd23eb2748bfbdd0899d62fc01358f627c56a7"

PREVIOUS = (
    (("D6F778370A26590C0016CDAB","D6F778380A26590C0016CDAB","D6F778390A26590C0016CDAB","D6F7783A0A26590C0016CDAB"), "AppleDBDMAAudio"),
    (("D6F7780F0A26590C0016CDAB","D6F778100A26590C0016CDAB","D6F778110A26590C0016CDAB","D6F778120A26590C0016CDAB"), "AudioI2SControl"),
    (("D6F7785A0A26590C0016CDAB","D6F7785B0A26590C0016CDAB","D6F7785C0A26590C0016CDAB","D6F7785D0A26590C0016CDAB"), "AudioDeviceTreeUpdater"),
    (("D6F7785F0A26590C0016CDAB","D6F778600A26590C0016CDAB","D6F778610A26590C0016CDAB","D6F778620A26590C0016CDAB"), "AppleDallasDriver"),
)
ENGINE = ("D6F778050A26590C0016CDAB","D6F778060A26590C0016CDAB","D6F778070A26590C0016CDAB","D6F778080A26590C0016CDAB")
FLOATLIB = ("D6F778000A26590C0016CDAB","D6F778010A26590C0016CDAB","D6F778020A26590C0016CDAB","D6F778030A26590C0016CDAB")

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

class Apple02DBDMAAudioPromotionTests(unittest.TestCase):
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

    def test_incremental_patch_is_exact_engine_and_floatlib_delta(self):
        baseline = (DONOR / PROJECT).read_text(encoding="latin-1")
        for ids, product in PREVIOUS: baseline = add_ppc(baseline, ids, product)
        expected = add_ppc(baseline, ENGINE, "Apple02DBDMAAudio")
        expected = add_ppc(expected, FLOATLIB, "libApple02DBDMAAudioFloatLib.a")
        current = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for ident in ENGINE + FLOATLIB:
            self.assertIn("VALID_ARCHS = ppc;", config_block(current, ident))
        expected_patch = "".join(difflib.unified_diff(
            baseline.splitlines(keepends=True), expected.splitlines(keepends=True),
            fromfile="a/" + ACTIVE_PATH + "/" + PROJECT,
            tofile="b/" + ACTIVE_PATH + "/" + PROJECT))
        patch = ROOT / "patches/AppleOnboardAudio-258.3.1-apple02-dbdma-ppc32.patch"
        self.assertEqual(patch.read_text(encoding="utf-8"), expected_patch)

    def test_target_dependency_and_floatlib_ppc_assembly(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        start = project.index("018F9560FFDDC63011CA29EB /* Apple02DBDMAAudio */ = {")
        end = project.index("\n\t\t};", start)
        target = project[start:end]
        self.assertEqual(target.count("PBXTargetDependency"), 1)
        self.assertIn("0325496BFFDDCAD711CA29EB /* PBXTargetDependency */", target)
        dep_start = project.index("0325496BFFDDCAD711CA29EB /* PBXTargetDependency */ = {")
        dep_end = project.index("\n\t\t};", dep_start)
        self.assertIn("Apple02DBDMAAudioFloatLib", project[dep_start:dep_end])
        clip = (ACTIVE / "AppleLegacyAudio/AppleDBDMAAudio/Apple02DBDMAAudioClip.c").read_text(encoding="latin-1")
        self.assertIn("#if\tdefined(__ppc__)", clip)
        for opcode in ("lwbrx", "lhbrx", "stwbrx", "stfiwx", "fctiw", "rlwimi"):
            self.assertIn(opcode, clip)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["accepted_targets"]["Apple02DBDMAAudio"]["abi"], "PPC32 only")
        self.assertEqual(manifest["accepted_targets"]["Apple02DBDMAAudioFloatLib"]["abi"], "PPC32 only")

    def test_snow_ioaudio_and_dbdma_contracts_cover_engine(self):
        engine = (ACTIVE / "AppleLegacyAudio/AppleDBDMAAudio/Apple02DBDMAAudioDMAEngine.h").read_text(encoding="latin-1")
        ioaudio = IOAUDIO.read_text(encoding="latin-1")
        dbdma = (XNU / "iokit/IOKit/ppc/IODBDMA.h").read_text(encoding="latin-1")
        for symbol in ("initHardware","performAudioEngineStart","performAudioEngineStop","getCurrentSampleFrame","clipOutputSamples","convertInputSamples","performFormatChange","stop"):
            self.assertIn(symbol, engine); self.assertIn(symbol, ioaudio)
        service = (XNU / "iokit/IOKit/IOService.h").read_text(encoding="latin-1")
        self.assertIn("willTerminate", engine)
        self.assertIn("willTerminate", service)
        source = (ACTIVE / "AppleLegacyAudio/AppleDBDMAAudio/Apple02DBDMAAudioDMAEngine.cpp").read_text(encoding="latin-1")
        for symbol in ("IODBDMAStart","IODBDMAStop","IODBDMAReset","IOGetDBDMAChannelStatus","IOSetDBDMAChannelControl","IOSetDBDMABranchSelect"):
            self.assertIn(symbol, source); self.assertIn(symbol, dbdma)

    def test_provider_and_optional_isub_boundaries_are_explicit(self):
        source = (ACTIVE / "AppleLegacyAudio/AppleDBDMAAudio/Apple02DBDMAAudioDMAEngine.cpp").read_text(encoding="latin-1")
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        self.assertIn('#include "Apple02Audio.h"', source)
        self.assertIn("((Apple02Audio *)audioDevice)", source)
        self.assertIn('serviceMatching ("AppleiSubEngine")', source)
        self.assertIn('#include "AppleiSubEngine.h"', (ACTIVE / "AppleLegacyAudio/AppleDBDMAAudio/Apple02DBDMAAudioDMAEngine.h").read_text(encoding="latin-1"))
        self.assertNotIn("AppleiSubEngine.cpp", project)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertIn("Apple02Audio remains unaccepted", manifest["accepted_targets"]["Apple02DBDMAAudio"]["runtime_provider_boundary"])
        self.assertIn("implementation is not represented", manifest["optional_runtime_boundary"]["AppleiSubEngine"])

if __name__ == "__main__": unittest.main()
