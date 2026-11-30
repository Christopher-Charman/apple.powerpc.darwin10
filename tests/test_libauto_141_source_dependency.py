"""Source-only contract for recovered Snow Leopard libauto-141 GC source."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIBAUTO = ROOT / "src/releases/10.6/libauto-141"


class Libauto141DependencyTests(unittest.TestCase):
    def test_exact_tree_identity(self):
        tree = subprocess.check_output(
            ["git", "rev-parse", "HEAD:src/releases/10.6/libauto-141"],
            cwd=str(ROOT),
            universal_newlines=True,
        ).strip()
        self.assertEqual(tree, "af6613690cde12aba7da82927ba2c694045f5339")

    def test_ppc64_gc_runtime_paths_exist(self):
        config = (LIBAUTO / "AutoConfiguration.h").read_text()
        defs = (LIBAUTO / "AutoDefs.h").read_text()
        thread = (LIBAUTO / "AutoThread.cpp").read_text()
        util = (LIBAUTO / "auto_impl_utilities.c").read_text()

        self.assertIn("__ppc64__", config)
        self.assertIn("#elif defined(__ppc64__)", defs)
        self.assertIn("#elif defined(__ppc64__)", thread)
        self.assertIn("#elif defined(__ppc64__)", util)
        self.assertIn("OSAtomicCompareAndSwapPtr", (LIBAUTO / "auto_zone.cpp").read_text())

    def test_dstools_has_concrete_gc_consumer(self):
        project = (
            ROOT
            / "src/powerpc/DSTools-134/DSTools.xcodeproj/project.pbxproj"
        ).read_text()
        self.assertGreaterEqual(project.count("GCC_ENABLE_OBJC_GC = YES;"), 3)
        self.assertIn("PRODUCT_NAME = DSObjCWrappers;", project)
        self.assertIn('VALID_ARCHS = "x86_64 ppc i386 ppc64";', project)


if __name__ == "__main__":
    unittest.main()
