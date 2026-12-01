"""Source-only guards for X11apps and its X11libs executable slices."""

import difflib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("X11apps-30.1/build")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/X11apps-30.1-ppc32-exec-arch.patch"
MANIFEST = ROOT / "patches/X11apps-30.1-ppc32-exec-arch.json"
OLD = '            $arch_flags_exec .= " -arch $arch " unless $arch =~ /ppc/;'
NEW = '            $arch_flags_exec .= " -arch $arch " unless $arch =~ /ppc64/;'
LIBS_RELATIVE = Path("X11libs-40.3/build")
LIBS_UPSTREAM = ROOT / "src/releases/10.6.8" / LIBS_RELATIVE
LIBS_WORKING = ROOT / "src/powerpc" / LIBS_RELATIVE
LIBS_PATCH = ROOT / "patches/X11libs-40.3-ppc32-helper-arch.patch"
LIBS_MANIFEST = ROOT / "patches/X11libs-40.3-ppc32-helper-arch.json"
LIBS_OLD = '        sys_print_nodie("lipo $fname -verify_arch ppc && lipo -remove ppc -output $fname $fname");'
LIBS_NEW = '        sys_print_nodie("lipo $fname -verify_arch ppc64 && lipo -remove ppc64 -output $fname $fname");'


class X11appsPowerPCExecutableArchitectureTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(upstream.count(OLD), 1)
        self.assertEqual(working, upstream.replace(OLD, NEW, 1))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True), working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "43531ce33f61a37652542c59433542890b986566")
        self.assertEqual(manifest["upstream_commit"], "0c764f59596b10773f667b7cc660d366cd8e0150")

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
        self.assertEqual(
            [a for a in ("ppc", "ppc64", "i386", "x86_64") if selected(ordinary.group(1), a)],
            ["ppc", "i386", "x86_64"],
        )
        self.assertEqual(
            [a for a in ("ppc", "ppc64", "i386", "x86_64") if selected(release.group(1), a)],
            ["ppc", "i386"],
        )
        self.assertIn('$ENV{CFLAGS}="-I$ENV{DSTROOT}$prefix/include -D__DEBUG__ -ggdb3 -Os -pipe $arch_flags_exec', working)
        self.assertIn('$ENV{LDFLAGS}="-pipe $arch_flags_exec";', working)
        self.assertIn('set_arch_exec();', working)


class X11libsPowerPCHelperArchitectureTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = LIBS_UPSTREAM.read_text()
        working = LIBS_WORKING.read_text()
        self.assertEqual(upstream.count(LIBS_OLD), 1)
        self.assertEqual(working, upstream.replace(LIBS_OLD, LIBS_NEW, 1))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True), working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(LIBS_RELATIVE),
            tofile="b/src/powerpc/" + str(LIBS_RELATIVE),
        ))
        self.assertEqual(LIBS_PATCH.read_text(), expected_patch)
        manifest = json.loads(LIBS_MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "0a3bd1ecdabae1d06e1a9f64ac817584d062d88e")
        self.assertEqual(manifest["upstream_commit"], "24471465297e852d16b6dd95d8138b7a7a3c10c2")

    def test_ppc32_helper_slices_are_retained(self):
        working = LIBS_WORKING.read_text()
        lipoexec = re.search(r'sub lipoexec \{(.*?)\n\}', working, re.S)
        self.assertIsNotNone(lipoexec)
        release, ordinary = lipoexec.group(1).split('    } else {', 1)
        self.assertIn('lipo -remove x86_64', release)
        self.assertIn('lipo -remove ppc64', release)
        self.assertIn('lipo $fname -verify_arch ppc64 && lipo -remove ppc64', ordinary)
        self.assertNotRegex(ordinary, r'\b-remove ppc\b')
        for helper in ("cxpm", "sxpm", "makestrs"):
            self.assertIn('lipoexec("$ENV{DSTROOT}$prefix/bin/' + helper + '");', working)
        self.assertIn('$arch_flags .= " -arch $arch ";', working)


if __name__ == "__main__":
    unittest.main()
