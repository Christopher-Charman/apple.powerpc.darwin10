"""Source-only X11fonts PPC32 executable architecture regression checks."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("X11fonts-10.2/build")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/X11fonts-10.2-ppc32-exec-arch.patch"
MANIFEST = ROOT / "patches/X11fonts-10.2-ppc32-exec-arch.json"
OLD = '            $arch_flags_exec .= " -arch $arch " unless $arch =~ /ppc/;'
NEW = '            $arch_flags_exec .= " -arch $arch " unless $arch =~ /ppc64/;'


class X11fontsPowerPCExecutableArchitectureTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_bytes()
        working = WORKING.read_bytes()
        blob = b"blob " + str(len(upstream)).encode() + b"\0" + upstream
        self.assertEqual(hashlib.sha1(blob).hexdigest(),
                         "a595958a5a000f9b617eee711f5b0ae29e01ba13")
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
        self.assertEqual(manifest["source_tree_sha"],
                         "c5f3252a064147dc443d70eae26e7262cd1dd811")
        self.assertEqual(manifest["upstream_commit"],
                         "9de5daa6717670ada90f1a33b91fb56f7a332fa3")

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
                        working.index('build("font-util");'))
        self.assertIn('$ENV{CFLAGS}="-I$ENV{DSTROOT}$prefix/include -D__DEBUG__ -ggdb3 -Os -pipe $arch_flags_exec', working)
        self.assertIn('$ENV{LDFLAGS}="-pipe $arch_flags_exec";', working)


if __name__ == "__main__":
    unittest.main()
