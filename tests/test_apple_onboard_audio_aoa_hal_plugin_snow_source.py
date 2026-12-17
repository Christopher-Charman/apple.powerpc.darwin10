"""Source/build-policy guard for the SDK-bound AOAHALPlugin PowerPC target."""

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
MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-aoa-hal-plugin-ppc.json"
ACCEPTANCE_TREE = "d206c601e7c8726350d4914de8d0507115400470"
DONOR_TREE = "88fd23eb2748bfbdd0899d62fc01358f627c56a7"
CONFIGS = (
    "D6F778280A26590C0016CDAB",
    "D6F778290A26590C0016CDAB",
    "D6F7782A0A26590C0016CDAB",
    "D6F7782B0A26590C0016CDAB",
)


def go(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    )


def obj(path):
    return go("rev-parse", "HEAD:" + path).strip()


def blobs(path):
    result = {}
    for line in go("ls-tree", "-r", "HEAD:" + path).splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[name] = (mode, sha)
    return result


def block(source, ident):
    marker = "\t\t" + ident + " /* "
    start = source.index(marker)
    end = source.index("\n\t\t};", start)
    return source[start:end]


def exact_section(source, marker):
    start = source.index(marker)
    end = source.index("\n\t\t};", start)
    return source[start:end]


class AOAHALPluginTests(unittest.TestCase):
    def test_manifest_and_implementation_identity(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], ACCEPTANCE_TREE)
        self.assertEqual(obj(DONOR_PATH), DONOR_TREE)
        active, donor = blobs(ACTIVE_PATH), blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))
        self.assertEqual({p for p in active if active[p] != donor[p]}, {PROJECT} | SOURCE_GAP_FILES)
        for path in active:
            if path.endswith((".c", ".cpp", ".h", ".m", ".mm", ".s", ".S")) and path not in SOURCE_GAP_FILES:
                self.assertEqual(active[path], donor[path], path)

    def test_target_is_one_source_zero_dependency_ppc_bundle(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for ident, name in zip(CONFIGS, ("Debug", "Debug_KPrintf", "Release", "Default")):
            cfg = block(project, ident)
            self.assertIn("PRODUCT_NAME = AOAHALPlugin;", cfg)
            self.assertEqual(cfg.count("VALID_ARCHS = ppc;"), 1)
            self.assertIn("name = " + name + ";", cfg)
        target = block(project, "017EA98300C2DA887F000001")
        dep_start = target.index("dependencies = (")
        dep_end = target.index(");", dep_start)
        self.assertEqual(target[dep_start:dep_end].strip(), "dependencies = (")
        source_phase = exact_section(
            project, "\t\t017EA98600C2DA887F000001 /* Sources */ = {"
        )
        self.assertEqual(source_phase.count(" in Sources */"), 1)
        self.assertIn("AOAHALPlugin.c in Sources", source_phase)
        self.assertIn("isa = PBXBundleTarget;", target)
        self.assertIn("AOAHALPlugin.bundle", target)

    def test_incremental_patch_contains_only_four_arch_insertions(self):
        patch = (ROOT / "patches/AppleOnboardAudio-258.3.1-aoa-hal-plugin-ppc.patch").read_text()
        self.assertEqual(patch.count("+\t\t\t\tVALID_ARCHS = ppc;"), 4)
        removed = [
            line for line in patch.splitlines()
            if line.startswith("-") and not line.startswith("---")
        ]
        self.assertEqual(removed, [])

    def test_framework_dependencies_and_sdk_boundary_are_explicit(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        phase = exact_section(
            project, "\t\t017EA98700C2DA887F000001 /* Frameworks */ = {"
        )
        for framework in ("CoreFoundation.framework", "CoreAudio.framework", "IOKit.framework"):
            self.assertIn(framework + " in Frameworks", phase)
        self.assertEqual(phase.count(" in Frameworks */"), 3)

        source = (ACTIVE / "HALPlugin/AOAHALPlugin.c").read_text(encoding="latin-1")
        header = (ACTIVE / "HALPlugin/AOAHALPlugin.h").read_text(encoding="latin-1")
        self.assertIn("<CoreAudio/AudioDriverPlugIn.h>", header)
        self.assertIn("<CoreFoundation/CoreFoundation.h>", source)
        for api in (
            "IORegistryEntryCreateIterator",
            "IOObjectConformsTo",
            "IORegistryEntryCreateCFProperty",
            "IOIteratorNext",
            "IOObjectRelease",
        ):
            self.assertIn(api, source)

        self.assertTrue(go("ls-files", "*CoreFoundation.h").strip())
        self.assertTrue(go("ls-files", "*IOKitLib.h").strip())
        self.assertEqual(go("ls-files", "*AudioDriverPlugIn.h").strip(), "")
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(
            manifest["acceptance_class"], "Snow SDK-bound source/build target"
        )
        self.assertIn(
            "not represented",
            manifest["external_snow_sdk_boundary"]["source_graph_status"],
        )
        self.assertEqual(
            manifest["external_snow_sdk_boundary"]["CoreAudio"],
            ["CoreAudio.framework", "CoreAudio/AudioDriverPlugIn.h"],
        )

    def test_source_has_no_architecture_specific_branch(self):
        source = (ACTIVE / "HALPlugin/AOAHALPlugin.c").read_text(encoding="latin-1")
        for token in ("__ppc__", "__i386__", "__x86_64__", "TARGET_CPU", "__LP64__"):
            self.assertNotIn(token, source)


if __name__ == "__main__":
    unittest.main()
