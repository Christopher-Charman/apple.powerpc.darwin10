"""Source-only regression for the clang-23 PowerPC LLVM target selection."""

import difflib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/clang-23"
PRISTINE = ROOT / "src/releases/10.6.8/clang-23"
PATCH = ROOT / "patches/clang-23-ppc-llvm-target.patch"


class Clang23PPCTargetSourceTests(unittest.TestCase):
    def test_one_line_delta_from_official_release(self):
        before = (PRISTINE / "Makefile").read_text(encoding="utf-8")
        after = (ACTIVE / "Makefile").read_text(encoding="utf-8")
        old_token = "--enable-targets=x86 " + chr(92)
        new_token = "--enable-targets=x86,powerpc " + chr(92)
        self.assertEqual(before.count(old_token), 1)
        self.assertEqual(after, before.replace(old_token, new_token))
        expected_patch = "".join(difflib.unified_diff(
            before.splitlines(keepends=True),
            after.splitlines(keepends=True),
            fromfile="a/src/powerpc/clang-23/Makefile",
            tofile="b/src/powerpc/clang-23/Makefile",
        ))
        self.assertEqual(PATCH.read_text(encoding="utf-8"), expected_patch)

    def test_both_targets_are_accepted_by_bundled_configure(self):
        makefile = (ACTIVE / "Makefile").read_text(encoding="utf-8")
        options = re.findall(r"--enable-targets=([^\s\\]+)", makefile)
        self.assertEqual(options, ["x86,powerpc"])
        configure = (ACTIVE / "clang/configure").read_text(encoding="utf-8")
        for token, backend in (("x86", "X86"), ("powerpc", "PowerPC")):
            pattern = rf"\b{token}\)\s+TARGETS_TO_BUILD=\"{backend} \$TARGETS_TO_BUILD\""
            self.assertIsNotNone(re.search(pattern, configure))

    def test_ppc_source_and_existing_driver_fallback(self):
        writer = (ACTIVE / "clang/lib/Target/PowerPC/PPCMachOWriterInfo.cpp").read_text(encoding="utf-8")
        targets = (ACTIVE / "clang/tools/clang/lib/Basic/Targets.cpp").read_text(encoding="utf-8")
        driver = (ACTIVE / "clang/tools/clang/lib/Driver/HostInfo.cpp").read_text(encoding="utf-8")
        self.assertIn("HDR_CPU_TYPE_POWERPC", writer)
        self.assertIn("class DarwinPPCTargetInfo", targets)
        self.assertIn("class DarwinPPC64TargetInfo", targets)
        self.assertIn("new toolchains::Darwin_GCC(*this, ArchName", driver)


if __name__ == "__main__":
    unittest.main()
