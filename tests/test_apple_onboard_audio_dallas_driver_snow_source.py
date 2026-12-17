"""Source/API guard for the accepted AppleDallasDriver PPC32 target."""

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
MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-dallas-driver-ppc32.json"
ACCEPTANCE_TREE = "a27aac0066897b6c97a3df271f6f53e705b3579d"
DONOR_TREE = "88fd23eb2748bfbdd0899d62fc01358f627c56a7"

DBDMA = ("D6F778370A26590C0016CDAB","D6F778380A26590C0016CDAB","D6F778390A26590C0016CDAB","D6F7783A0A26590C0016CDAB")
I2S = ("D6F7780F0A26590C0016CDAB","D6F778100A26590C0016CDAB","D6F778110A26590C0016CDAB","D6F778120A26590C0016CDAB")
UPDATER = ("D6F7785A0A26590C0016CDAB","D6F7785B0A26590C0016CDAB","D6F7785C0A26590C0016CDAB","D6F7785D0A26590C0016CDAB")
DALLAS = ("D6F7785F0A26590C0016CDAB","D6F778600A26590C0016CDAB","D6F778610A26590C0016CDAB","D6F778620A26590C0016CDAB")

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

class AppleDallasDriverPromotionTests(unittest.TestCase):
    def test_acceptance_manifest_and_implementation_identity(self):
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

    def test_incremental_patch_is_exact_dallas_delta(self):
        baseline = (DONOR / PROJECT).read_text(encoding="latin-1")
        baseline = add_ppc(baseline, DBDMA, "AppleDBDMAAudio")
        baseline = add_ppc(baseline, I2S, "AudioI2SControl")
        baseline = add_ppc(baseline, UPDATER, "AudioDeviceTreeUpdater")
        expected = add_ppc(baseline, DALLAS, "AppleDallasDriver")
        current = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for ident in DALLAS:
            self.assertIn("VALID_ARCHS = ppc;", config_block(current, ident))
        expected_patch = "".join(difflib.unified_diff(
            baseline.splitlines(keepends=True), expected.splitlines(keepends=True),
            fromfile="a/" + ACTIVE_PATH + "/" + PROJECT,
            tofile="b/" + ACTIVE_PATH + "/" + PROJECT))
        patch = ROOT / "patches/AppleOnboardAudio-258.3.1-dallas-driver-ppc32.patch"
        self.assertEqual(patch.read_text(encoding="utf-8"), expected_patch)

    def test_target_is_one_source_dependency_free_and_ppc32(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for ident in DALLAS:
            block = config_block(project, ident)
            self.assertIn("MODULE_NAME = com.apple.driver.AppleDallasDriver;", block)
            self.assertEqual(block.count("VALID_ARCHS = ppc;"), 1)
        start = project.index("F6635A3C017C901C01CE1665 /* AppleDallasDriver */ = {")
        end = project.index("\n\t\t};", start)
        target = project[start:end]
        dep_start, dep_end = target.index("dependencies = ("), target.index(");", target.index("dependencies = ("))
        self.assertEqual(target[dep_start:dep_end].strip(), "dependencies = (")
        self.assertIn("<string>AppleMacIODevice</string>", target)
        self.assertIn("<string>extint-gpio3</string>", target)
        self.assertIn("<string>extint-gpio16</string>", target)
        phase_start = project.index("F6635A3F017C901C01CE1665 /* Sources */ = {")
        phase_end = project.index("\n\t\t};", phase_start)
        phase = project[phase_start:phase_end]
        self.assertEqual(phase.count(" in Sources */"), 1)
        self.assertIn("AppleDallasDriver.cpp in Sources", phase)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["accepted_target"]["abi"], "PPC32 only")

    def test_snow_mapping_registry_timing_and_provider_apis_exist(self):
        source = (ACTIVE / "AppleLegacyAudio/AppleDallasDriver/AppleDallasDriver.cpp").read_text(encoding="latin-1")
        registry = (XNU / "iokit/IOKit/IORegistryEntry.h").read_text(encoding="latin-1")
        memory = (XNU / "iokit/IOKit/IODeviceMemory.h").read_text(encoding="latin-1")
        descriptor = (XNU / "iokit/IOKit/IOMemoryDescriptor.h").read_text(encoding="latin-1")
        iolib = (XNU / "iokit/IOKit/IOLib.h").read_text(encoding="latin-1")
        clock = (XNU / "osfmk/kern/clock.h").read_text(encoding="latin-1")
        macio = (XNU / "iokit/IOKit/platform/AppleMacIODevice.h").read_text(encoding="latin-1")
        for symbol in ("getChildIterator", "getProperty"):
            self.assertIn(symbol, source); self.assertIn(symbol, registry)
        self.assertIn("IODeviceMemory::withRange", source); self.assertIn("withRange", memory)
        self.assertIn("gpioRegMem->map", source); self.assertIn("virtual IOMemoryMap *", descriptor)
        for symbol in ("IODelay", "IOSleep", "OSSynchronizeIO"):
            self.assertIn(symbol, source); self.assertIn(symbol, iolib)
        self.assertIn("clock_get_uptime", source); self.assertIn("clock_get_uptime", clock)
        self.assertIn("class AppleMacIODevice : public IOService", macio)

    def test_ppc32_physical_address_boundary_is_explicit(self):
        source = (ACTIVE / "AppleLegacyAudio/AppleDallasDriver/AppleDallasDriver.cpp").read_text(encoding="latin-1")
        types = (XNU / "iokit/IOKit/IOTypes.h").read_text(encoding="latin-1")
        self.assertIn("UInt32          *gpioAddr", source)
        self.assertIn("IODeviceMemory::withRange (*gpioAddr, sizeof (UInt8))", source)
        self.assertIn("typedef UInt32\tIOPhysicalAddress32;", types)
        self.assertIn("typedef UInt64\tIOPhysicalAddress64;", types)
        self.assertIn("typedef IOPhysicalAddress32\t IOPhysicalAddress;", types)

if __name__ == "__main__": unittest.main()
