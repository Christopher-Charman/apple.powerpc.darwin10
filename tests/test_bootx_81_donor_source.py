"""Source-only contract for recovered Leopard BootX-81 donor source."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOTX = ROOT / "src/releases/10.5.8/BootX-81"


class BootX81DonorTests(unittest.TestCase):
    def test_exact_tree_identity(self):
        tree = subprocess.check_output(
            ["git", "rev-parse", "HEAD:src/releases/10.5.8/BootX-81"],
            cwd=str(ROOT),
            universal_newlines=True,
        ).strip()
        self.assertEqual(tree, "bbdabe9d297a565705316039581861f438791389")

    def test_powerpc_boot_contract(self):
        preamble = (BOOTX / "bootx.tproj/Makefile.preamble").read_text()
        postamble = (BOOTX / "bootx.tproj/Makefile.postamble").read_text()
        printf = (BOOTX / "bootx.tproj/libclite.subproj/printf.c").read_text()

        self.assertIn("INCLUDED_ARCHS=ppc", preamble)
        self.assertIn("/usr/standalone/ppc", postamble)
        self.assertIn("bootx.bootinfo", postamble)
        self.assertIn("bootx.xcoff", postamble)
        self.assertIn("OSBacktrace_ppc", printf)
        self.assertIn("#if __ppc__", printf)


if __name__ == "__main__":
    unittest.main()
