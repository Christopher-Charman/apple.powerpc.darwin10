"""Source-only guard for libffi-15 PPC64 Release architecture restoration."""

import difflib
import hashlib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
COMPONENT = "libffi-15"
RELATIVE = Path(COMPONENT) / "libffi.xcodeproj/project.pbxproj"
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/libffi-15-ppc64-release-arch.patch"
DEBUG_PATCH = ROOT / "patches/libffi-15-ppc-debug-native-arch.patch"
DEBUG_MANIFEST = ROOT / "patches/libffi-15-ppc-debug-native-arch.json"
MANIFEST = ROOT / "patches/libffi-15-ppc64-release-arch.json"
SOURCE_ROOT = ROOT / "src/powerpc" / COMPONENT

OLD = """\t\t\t\tARCHS = (
\t\t\t\t\tppc,
\t\t\t\t\ti386,
\t\t\t\t\tx86_64,
\t\t\t\t);"""
NEW = """\t\t\t\tARCHS = (
\t\t\t\t\tppc,
\t\t\t\t\tppc64,
\t\t\t\t\ti386,
\t\t\t\t\tx86_64,
\t\t\t\t);"""


DEBUG_OLD = '\t\t\t\tOTHER_CFLAGS = (\n\t\t\t\t\t"-DMACOSX",\n\t\t\t\t\t"-arch",\n\t\t\t\t\tppc64,\n\t\t\t\t);'
DEBUG_NEW = '\t\t\t\tOTHER_CFLAGS = (\n\t\t\t\t\t"-DMACOSX",\n\t\t\t\t);'

class LibffiPPC64ReleaseArchitectureTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        pristine = UPSTREAM.read_bytes()
        working = WORKING.read_bytes()
        blob = b"blob " + str(len(pristine)).encode() + b"\0" + pristine
        self.assertEqual(
            hashlib.sha1(blob).hexdigest(),
            "2ebb70873f1394ba777b54499ab8c2ef0d8bf4bb",
        )

        upstream = pristine.decode()
        expected = upstream.replace(OLD, NEW, 1)
        self.assertEqual(upstream.count(OLD), 1)
        corrected = expected.replace(DEBUG_OLD, DEBUG_NEW, 1)
        self.assertEqual(expected.count(DEBUG_OLD), 1)
        self.assertEqual(working.decode(), corrected)

        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            expected.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)
        debug_patch = "".join(difflib.unified_diff(
            expected.splitlines(keepends=True),
            corrected.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(DEBUG_PATCH.read_text(), debug_patch)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(
            manifest["source_tree_sha"],
            "b0e5c056f7ba9131a8580f30936d557e00409ad5",
        )
        self.assertEqual(
            manifest["upstream_commit"],
            "11f305b05348a944dd6b6b49f776886ddc797496",
        )
        self.assertEqual(manifest["predecessor_tag"], "libffi-10")
        self.assertEqual(
            manifest["predecessor_commit"],
            "61a33a3d7f1c89c93d19d761b8d854bcbea23232",
        )
        debug_manifest = json.loads(DEBUG_MANIFEST.read_text())
        self.assertEqual(debug_manifest["source_tree_sha"], manifest["source_tree_sha"])
        self.assertEqual(debug_manifest["upstream_commit"], manifest["upstream_commit"])
        self.assertEqual(debug_manifest["prior_patch"], str(PATCH.relative_to(ROOT)))
        self.assertEqual(debug_manifest["patch"], str(DEBUG_PATCH.relative_to(ROOT)))

    def test_debug_native_arch_without_forced_ppc64(self):
        project = WORKING.read_text()
        debug = project.split("1DEB91F008733DB70010E9CD /* Debug */ = {", 1)[1].split("\t\t};", 1)[0]
        target_debug = project.split("259F43240C28CBD900537400 /* Debug */ = {", 1)[1].split("\t\t};", 1)[0]
        self.assertIn('ARCHS = "$(NATIVE_ARCH_ACTUAL)";', debug)
        self.assertIn(DEBUG_NEW, debug)
        self.assertNotIn('"-arch"', debug)
        self.assertNotIn("ARCHS =", target_debug)
        self.assertIn("ppc-ffi_darwin.c in Sources", project)
        self.assertIn("ppc-darwin_closure.S in Sources", project)
        self.assertIn("ppc64-darwin_closure.S in Sources", project)

    def test_ppc64_implementation_is_retained_and_release_inherits_archs(self):
        project = WORKING.read_text()
        ppc_c = (SOURCE_ROOT / "powerpc/ppc-ffi_darwin.c").read_text()
        ppc_s = (SOURCE_ROOT / "powerpc/ppc-darwin.S").read_text()
        target_header = (SOURCE_ROOT / "include/ffitarget.h").read_text()

        self.assertIn(NEW, project)
        self.assertIn("ppc64-darwin_closure.S in Sources", project)
        self.assertIn("#if defined(__ppc64__)", ppc_c)
        self.assertIn("#if defined(__ppc64__)", ppc_s)
        self.assertIn(
            "#elif defined(__ppc__) || defined(__ppc64__)",
            target_header,
        )

        target_release = project.split(
            "259F43250C28CBD900537400 /* Release */ = {", 1
        )[1].split("\t\t};", 1)[0]
        self.assertNotIn("ARCHS =", target_release)
        self.assertIn("PRODUCT_NAME = ffi;", target_release)


if __name__ == "__main__":
    unittest.main()
