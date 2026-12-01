"""Source-only regression checks for X11misc PPC32 executable selection."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("X11misc-10.1/build")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/X11misc-10.1-ppc32-exec-arch.patch"
MANIFEST = ROOT / "patches/X11misc-10.1-ppc32-exec-arch.json"
OLD = '            $arch_flags_exec .= " -arch $arch " unless $arch =~ /ppc/;'
NEW = '            $arch_flags_exec .= " -arch $arch " unless $arch =~ /ppc64/;'


class X11miscPowerPCExecutableArchitectureTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_bytes()
        working = WORKING.read_bytes()
        blob = b"blob " + str(len(upstream)).encode() + b"\0" + upstream
        self.assertEqual(hashlib.sha1(blob).hexdigest(),
                         "e979c34694115ce1d05f747da8648812bcbf6750")
        self.assertEqual(upstream.count(OLD.encode()), 1)
        self.assertEqual(working, upstream.replace(OLD.encode(), NEW.encode(), 1))
        expected_patch = "".join(difflib.unified_diff(
            upstream.decode().splitlines(keepends=True),
            working.decode().splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree"],
                         "src/releases/10.6.8/X11misc-10.1")
        self.assertEqual(manifest["source_tree_sha"],
                         "872181c04b70bacb1fdf590ff26cc78477d7ca6e")
        self.assertEqual(manifest["upstream_tag"], "X11misc-10.1")
        self.assertEqual(manifest["upstream_commit"],
                         "783125bb8977157c29e65e17b6ee209bd7d75b1c")
        self.assertEqual(manifest["patch"], str(PATCH.relative_to(ROOT)))

    def test_architecture_filters_and_flag_consumers(self):
        working = WORKING.read_text()
        block = re.search(
            r'if\(\$ENV\{MACOSFORGE_RELEASE\} eq "YES"\) \{'
            r'(?P<release>.*?)\} else \{(?P<ordinary>.*?)\}',
            working, re.S,
        )
        self.assertIsNotNone(block)
        release = re.search(r'unless \$arch =~ /([^/]+)/;', block.group("release"))
        ordinary = re.search(r'unless \$arch =~ /([^/]+)/;', block.group("ordinary"))
        self.assertIsNotNone(release)
        self.assertIsNotNone(ordinary)
        self.assertEqual(release.group(1), "64")
        self.assertEqual(ordinary.group(1), "ppc64")
        selected = lambda pattern, arch: not re.search(pattern, arch)
        archs = ("ppc", "ppc64", "i386", "x86_64")
        self.assertEqual([a for a in archs if selected(ordinary.group(1), a)],
                         ["ppc", "i386", "x86_64"])
        self.assertEqual([a for a in archs if selected(release.group(1), a)],
                         ["ppc", "i386"])
        self.assertIn('set_arch_exec();', working)
        self.assertLess(working.index('set_arch_exec();'),
                        working.index('build("gccmakedep");'))
        self.assertIn(' -pipe $arch_flags_exec -D_FORTIFY_SOURCE=2', working)
        self.assertIn('$ENV{LDFLAGS}="-pipe $arch_flags_exec";', working)
        for module in ("gccmakedep", "lndir", "makedepend", "xorg-sgml", "xorg-docs"):
            self.assertIn('build("' + module + '");', working)


if __name__ == "__main__":
    unittest.main()
