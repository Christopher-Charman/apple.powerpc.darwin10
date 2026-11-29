"""Source-only guard for libstdcxx-39 PowerPC64 multilib restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("libstdcxx-39/Makefile")
PRISTINE = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
APPLE_PATCH = ROOT / "src/powerpc/libstdcxx-39/patches-4.2.1/noppc64.patch"
SIBLING = ROOT / "src/powerpc/libstdcxx_40-5/Makefile"
PATCH = ROOT / "patches/libstdcxx-39-ppc64-multilib.patch"
MANIFEST = ROOT / "patches/libstdcxx-39-ppc64-multilib.json"

OLD = "\t\t noppc64.patch abi-stdio.patch abi-stdio-filebuf.patch \\\n"
NEW = "\t\t abi-stdio.patch abi-stdio-filebuf.patch \\\n"


class Libstdcxx39PowerPC64MultilibTests(unittest.TestCase):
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
        self.assertEqual(
            manifest["source_tree_sha"],
            "93428c92b0acac6a9d9e51593a502426b941e997",
        )
        self.assertEqual(
            manifest["upstream_commit"],
            "dac27f80215d2c496945244c2cc83fadca676335",
        )

    def test_ppc64_suppression_is_preserved_but_not_applied(self):
        pristine = PRISTINE.read_text()
        working = WORKING.read_text()
        apple_patch = APPLE_PATCH.read_text()

        self.assertIn("noppc64.patch", pristine)
        self.assertNotIn("noppc64.patch", working)
        self.assertIn("MULTILIB_OPTIONS = m64", apple_patch)
        self.assertIn("MULTILIB_DIRNAMES = ppc64", apple_patch)
        self.assertIn("#MULTILIB_OPTIONS = m64", apple_patch)
        self.assertIn("#MULTILIB_DIRNAMES = ppc64", apple_patch)

    def test_existing_ppc64_output_contract_remains(self):
        working = WORKING.read_text()
        sibling = SIBLING.read_text()

        self.assertIn("for arch64 in ppc64 x86_64 v6", working)
        self.assertIn("powerpc64-apple-darwin$(CUR_OS_VERS)", working)
        self.assertIn("for arch64 in ppc64 x86_64", sibling)
        self.assertIn("powerpc64-apple-darwin$(CUR_OS_VERS)", sibling)


if __name__ == "__main__":
    unittest.main()
