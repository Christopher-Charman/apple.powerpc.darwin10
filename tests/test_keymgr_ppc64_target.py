"""Source-only guard for keymgr-22 PPC/PPC64 target restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("keymgr-22/keymgr.xcodeproj/project.pbxproj")
PRISTINE = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
SOURCE = ROOT / "src/powerpc/keymgr-22/keymgr.c"
PATCH = ROOT / "patches/keymgr-22-ppc64-target.patch"
MANIFEST = ROOT / "patches/keymgr-22-ppc64-target.json"

OLD = "\t\t\tbuildSettings = {\n\t\t\t\tBUILD_VARIANTS = (\n"
NEW = "\t\t\tbuildSettings = {\n\t\t\t\tARCHS = \"ppc ppc64\";\n\t\t\t\tBUILD_VARIANTS = (\n"


class KeymgrPPC64TargetTests(unittest.TestCase):
    def test_exact_pristine_delta_and_patch(self):
        pristine = PRISTINE.read_text()
        working = WORKING.read_text()

        self.assertEqual(pristine.count(OLD), 1)
        self.assertEqual(working, pristine.replace(OLD, NEW, 1))

        expected = "".join(difflib.unified_diff(
            pristine.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "ca43ae7e238ed29faaa3204c0c54a7cac6e514f1")
        self.assertEqual(manifest["upstream_commit"], "2be8b49dc839680794891e5f6e4ca0723d46793a")
        self.assertEqual(manifest["predecessor_commit"], "adea87d26a31162bbf92dba8b94c4bef1b0c3815")

    def test_ppc64_source_paths_remain_live(self):
        working = WORKING.read_text()
        source = SOURCE.read_text()

        self.assertIn('ARCHS = "ppc ppc64";', working)
        self.assertIn("#if defined(__ppc__) || defined(__ppc64__)", source)
        self.assertIn("OSAtomicCompareAndSwap64Barrier", source)
        self.assertIn("OSAtomicCompareAndSwap64", source)
        self.assertIn("#ifdef __LP64__", source)


if __name__ == "__main__":
    unittest.main()
