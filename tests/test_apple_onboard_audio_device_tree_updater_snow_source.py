"""Source/API guard for the accepted AudioDeviceTreeUpdater PowerPC target."""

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
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-device-tree-updater-ppc.json"
ACCEPTANCE_TREE = "c4b14e45eb40dd8bb5637f41fae0c51e21ec0999"
DONOR_TREE = "88fd23eb2748bfbdd0899d62fc01358f627c56a7"

DBDMA_CONFIGS = (
    "D6F778370A26590C0016CDAB",
    "D6F778380A26590C0016CDAB",
    "D6F778390A26590C0016CDAB",
    "D6F7783A0A26590C0016CDAB",
)
I2S_CONFIGS = (
    "D6F7780F0A26590C0016CDAB",
    "D6F778100A26590C0016CDAB",
    "D6F778110A26590C0016CDAB",
    "D6F778120A26590C0016CDAB",
)
UPDATER_CONFIGS = (
    "D6F7785A0A26590C0016CDAB",
    "D6F7785B0A26590C0016CDAB",
    "D6F7785C0A26590C0016CDAB",
    "D6F7785D0A26590C0016CDAB",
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


def config_block(project, ident):
    marker = "\t\t" + ident + " /* "
    start = project.index(marker)
    end = project.index("\n\t\t};", start)
    return project[start:end]


def add_ppc_constraints(project, ids, product):
    for ident in ids:
        marker = "\t\t" + ident + " /* "
        start = project.index(marker)
        end = project.index("\n\t\t};", start)
        block = project[start:end]
        needle = "\t\t\t\tPRODUCT_NAME = " + product + ";"
        if block.count(needle) != 1 or "VALID_ARCHS =" in block:
            raise AssertionError("unexpected baseline config " + ident)
        block = block.replace(
            needle, needle + "\n\t\t\t\tVALID_ARCHS = ppc;"
        )
        project = project[:start] + block + project[end:]
    return project


class AudioDeviceTreeUpdaterPromotionTests(unittest.TestCase):
    def test_manifest_and_implementation_identity(self):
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

    def test_incremental_patch_is_exact_updater_delta(self):
        donor = (DONOR / PROJECT).read_text(encoding="latin-1")
        baseline = add_ppc_constraints(donor, DBDMA_CONFIGS, "AppleDBDMAAudio")
        baseline = add_ppc_constraints(baseline, I2S_CONFIGS, "AudioI2SControl")
        expected = add_ppc_constraints(
            baseline, UPDATER_CONFIGS, "AudioDeviceTreeUpdater"
        )
        current = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for ident in UPDATER_CONFIGS:
            self.assertIn("VALID_ARCHS = ppc;", config_block(current, ident))
        patch = ROOT / "patches/AppleOnboardAudio-258.3.1-device-tree-updater-ppc.patch"
        expected_patch = "".join(difflib.unified_diff(
            baseline.splitlines(keepends=True),
            expected.splitlines(keepends=True),
            fromfile="a/" + ACTIVE_PATH + "/" + PROJECT,
            tofile="b/" + ACTIVE_PATH + "/" + PROJECT,
        ))
        self.assertEqual(patch.read_text(encoding="utf-8"), expected_patch)

    def test_target_is_one_source_dependency_free_and_ppc(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for ident in UPDATER_CONFIGS:
            block = config_block(project, ident)
            self.assertIn("MODULE_NAME = com.apple.iokit.AudioDeviceTreeUpdater;", block)
            self.assertIn("PRODUCT_NAME = AudioDeviceTreeUpdater;", block)
            self.assertEqual(block.count("VALID_ARCHS = ppc;"), 1)
        start = project.index("017D8EFD0032206011CE16D4 /* AudioDeviceTreeUpdater */ = {")
        end = project.index("\n\t\t};", start)
        target = project[start:end]
        dep_start = target.index("dependencies = (")
        dep_end = target.index(");", dep_start)
        self.assertEqual(target[dep_start:dep_end].strip(), "dependencies = (")
        phase_start = project.index("017D8F000032206011CE16D4 /* Sources */ = {")
        phase_end = project.index("\n\t\t};", phase_start)
        phase = project[phase_start:phase_end]
        self.assertEqual(phase.count(" in Sources */"), 1)
        self.assertIn("AppleDTUpdater.cpp in Sources", phase)
        self.assertIn("<string>PowerBook</string>", target)
        self.assertIn("<string>AAPL,PowerMac G3</string>", target)

    def test_snow_registry_and_device_tree_api_is_present(self):
        service = (XNU / "iokit/IOKit/IOService.h").read_text(encoding="latin-1")
        registry = (XNU / "iokit/IOKit/IORegistryEntry.h").read_text(encoding="latin-1")
        dt = (XNU / "iokit/IOKit/IODeviceTreeSupport.h").read_text(encoding="latin-1")
        source = (
            ACTIVE / "AppleLegacyAudio/AppleDeviceTreeUpdater/AppleDTUpdater.cpp"
        ).read_text(encoding="latin-1")
        self.assertIn("virtual bool start( IOService * provider );", service)
        for symbol in ("fromPath", "attachToParent", "getPropertyTable", "setName"):
            self.assertIn(symbol, registry)
            self.assertIn(symbol, source)
        self.assertIn("gIODTPlane", dt)
        self.assertIn("gIODTPlane", source)

    def test_manifest_records_no_audio_provider_dependency(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["accepted_target"]["project_dependencies"], [])
        self.assertEqual(manifest["accepted_target"]["source_file"], "AppleLegacyAudio/AppleDeviceTreeUpdater/AppleDTUpdater.cpp")
        self.assertEqual(manifest["mutation"], "incremental-project-build-settings-only")


if __name__ == "__main__":
    unittest.main()
