"""Source-only guard for zlib-23.4 PPC32/PPC64 Xcode restoration."""
import difflib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REL = Path("zlib-23.4/zlib.xcodeproj/project.pbxproj")
UPSTREAM = ROOT / "src/releases/10.6.8" / REL
ACTIVE = ROOT / "src/powerpc" / REL
PATCH = ROOT / "patches/zlib-23.4-ppc64-release-arch.patch"
MANIFEST = ROOT / "patches/zlib-23.4-ppc64-release-arch.json"
OLD = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
PPC32 = "\t\t\t\tARCHS = ppc;"
FINAL = '\t\t\t\tARCHS = "ppc ppc64";'

class Zlib234PPC64ReleaseArchitectureTests(unittest.TestCase):
    def test_final_cumulative_delta_preserves_32_64_policy(self):
        pristine = UPSTREAM.read_text()
        active = ACTIVE.read_text()
        self.assertEqual(pristine.count(OLD), 1)
        self.assertEqual(active, pristine.replace(OLD, FINAL, 1))
        self.assertEqual(active.count(FINAL), 1)
        self.assertNotIn(OLD, active)

    def test_incremental_patch_is_exact_from_pr111_state(self):
        pristine = UPSTREAM.read_text()
        prior = pristine.replace(OLD, PPC32, 1)
        active = ACTIVE.read_text()
        expected = "".join(difflib.unified_diff(
            prior.splitlines(keepends=True),
            active.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(REL),
            tofile="b/src/powerpc/" + str(REL),
        ))
        self.assertEqual(PATCH.read_text(), expected)

    def test_leopard_has_explicit_ppc64_zlib_precedent(self):
        plist = (ROOT / "tooling/darwinbuild/plists/9A581.plist").read_text()
        m = re.search(r"\n\t\tzlib = \{(.*?)\n\t\t\};", plist, re.S)
        self.assertIsNotNone(m)
        block = m.group(1)
        self.assertIn('RC_ARCHS = "ppc ppc64 i386 x86_64";', block)
        self.assertIn("version = 18;", block)

    def test_snow_product_remains_explicitly_32_64(self):
        pristine = UPSTREAM.read_text()
        self.assertIn(OLD, pristine)
        snow = (ROOT / "tooling/darwinbuild/plists/10A432.plist").read_text()
        self.assertIn('RC_ARCHS = "i386 x86_64";', snow)
        zlib = re.search(r"\n\t\tzlib = \{(.*?)\n\t\t\};", snow, re.S)
        self.assertIsNotNone(zlib)
        self.assertIn("version = 22;", zlib.group(1))

    def test_non_arm_path_is_generic_and_arm_acceleration_is_guarded(self):
        adler = (ROOT / "src/releases/10.6.8/zlib-23.4/zlib/adler32.c").read_text()
        inffast = (ROOT / "src/releases/10.6.8/zlib-23.4/zlib/inffast.c").read_text()
        arm_adler = (ROOT / "src/releases/10.6.8/zlib-23.4/zlib/arm/adler32vec.s").read_text()
        arm_fast = (ROOT / "src/releases/10.6.8/zlib-23.4/zlib/arm/inffast.s").read_text()
        self.assertIn("#if defined __arm__", adler)
        self.assertIn("#if defined _ARM_ARCH_6", adler)
        self.assertIn("#if defined __arm__", inffast)
        self.assertIn("#if defined _ARM_ARCH_6", arm_adler)
        self.assertIn("#if defined _ARM_ARCH_6", arm_fast)

        core = "\n".join(
            (ROOT / "src/releases/10.6.8/zlib-23.4/zlib" / p).read_text(errors="replace")
            for p in ("compress.c","crc32.c","deflate.c","inflate.c","inftrees.c","trees.c","uncompr.c","zutil.c")
        )
        for token in ("__ppc__", "__ppc64__", "__i386__", "__x86_64__", "WORDS_BIGENDIAN", "BYTE_ORDER"):
            self.assertNotIn(token, core)

    def test_manifest_records_separate_historical_stages(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["prior_source_prs"], [111, 414])
        self.assertEqual(m["prior_selector"], "ARCHS = ppc;")
        self.assertEqual(m["final_selector"], 'ARCHS = "ppc ppc64";')
        self.assertTrue(m["architecture_review"]["leopard_zlib_has_ppc64_precedent"])
        self.assertTrue(m["architecture_review"]["ppc64_restoration_scoped_to_xcode_build_policy"])

if __name__ == "__main__":
    unittest.main()
