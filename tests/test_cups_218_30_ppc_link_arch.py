"""Static source regression for the cups-218.30 PPC program link flag."""

import difflib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
REL = Path("cups-218.30/getldarchflags.sh")
SNAPSHOT = ROOT / "src/releases/10.6.8" / REL
WORKING = ROOT / "src/powerpc" / REL
MAKEFILE = ROOT / "src/powerpc/cups-218.30/Makefile"
COMPILER = ROOT / "src/powerpc/cups-218.30/cups/config-scripts/cups-compiler.m4"
PATCH = ROOT / "patches/cups-218.30-ppc-link-arch.patch"
MANIFEST = ROOT / "patches/cups-218.30-ppc-link-arch.json"
OLD = "i386 | x86_64)"
NEW = "i386 | ppc | x86_64)"


class CupsPPCLinkArchTests(unittest.TestCase):
    def test_exact_patch_and_pristine_snapshot(self):
        snapshot = SNAPSHOT.read_text()
        working = WORKING.read_text()
        self.assertEqual(snapshot.count(OLD), 1)
        self.assertEqual(working, snapshot.replace(OLD, NEW, 1))
        expected = "".join(difflib.unified_diff(
            snapshot.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(REL),
            tofile="b/src/powerpc/" + str(REL),
        ))
        self.assertEqual(PATCH.read_text(), expected)
        metadata = json.loads(MANIFEST.read_text())
        self.assertEqual(metadata["source_tree_sha"],
                         "3b98029a6dbb9b9820f4b0e4f8c8092da2e255d0")
        self.assertEqual(metadata["upstream_commit"],
                         "b6626b4c97835bef293050f1b2ca6732d6eadc57")
        self.assertEqual(metadata["changed_paths"],
                         ["src/powerpc/" + str(REL)])

    def test_ppc32_is_selected_for_program_links(self):
        source = WORKING.read_text()
        case = re.search(r"case \$arch in\s*([^)]*)\)", source)
        self.assertIsNotNone(case)
        accepted = [item.strip() for item in case.group(1).split("|")]
        self.assertEqual(accepted, ["i386", "ppc", "x86_64"])
        self.assertEqual([arch for arch in ("ppc", "ppc64")
                          if arch in accepted], ["ppc"])
        self.assertIn('ldarchflags="$ldarchflags -arch $arch"', source)

    def test_makefile_configure_handoff(self):
        makefile = MAKEFILE.read_text()
        compiler = COMPILER.read_text()
        self.assertIn('--with-archflags="$(RC_CFLAGS)"', makefile)
        self.assertIn('getldarchflags.sh $(RC_CFLAGS)` $(PPC_FLAGS)', makefile)
        self.assertIn('LDARCHFLAGS="$with_ldarchflags"', compiler)
        self.assertIn("-arch ppc64", compiler)


if __name__ == "__main__":
    unittest.main()
