"""Source-only regression guards for X11server's PPC32 executable slices."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
REL = Path("X11server-85.3/build")
UPSTREAM = ROOT / "src/releases/10.6.8" / REL
WORKING = ROOT / "src/powerpc" / REL
PATCH = ROOT / "patches/X11server-85.3-ppc32-exec-arch.patch"
MANIFEST = ROOT / "patches/X11server-85.3-ppc32-exec-arch.json"
OLD_FLAG = '            $arch_flags_exec .= " -arch $arch " unless $arch =~ /ppc/;'
NEW_FLAG = '            $arch_flags_exec .= " -arch $arch " unless $arch =~ /ppc64/;'
OLD_LIPO = '        sys_print_nodie("lipo $fname -verify_arch ppc && lipo -remove ppc -output $fname $fname");'
NEW_LIPO = '        sys_print_nodie("lipo $fname -verify_arch ppc64 && lipo -remove ppc64 -output $fname $fname");'


def git_blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


class X11serverPowerPCArchitectureTests(unittest.TestCase):
    def test_exact_release_delta_and_provenance(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(git_blob_sha(UPSTREAM.read_bytes()), "983bbd47d97ba12ff455ba3991006c9428d78f68")
        self.assertEqual(upstream.count(OLD_FLAG), 1)
        self.assertEqual(upstream.count(OLD_LIPO), 1)
        self.assertEqual(working, upstream.replace(OLD_FLAG, NEW_FLAG, 1).replace(OLD_LIPO, NEW_LIPO, 1))
        expected = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True), working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(REL),
            tofile="b/src/powerpc/" + str(REL),
        ))
        self.assertEqual(PATCH.read_text(), expected)
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "e60eee41aeee7024eb997b799288b91c0b0e7f7a")
        self.assertEqual(manifest["upstream_commit"], "4d3a4675e5087baa15ce380323516e60894cc04c")

    def test_snow_executables_keep_ppc32_and_reject_ppc64(self):
        source = WORKING.read_text()
        block = re.search(
            r'foreach \$arch \(split\(/ /,\$ENV\{RC_ARCHS\}\)\) \{'
            r'(?P<body>.*?)\n    \}', source, re.S,
        )
        self.assertIsNotNone(block)
        modes = re.search(
            r'if\(\$ENV\{MACOSFORGE_LEO\} eq "YES"\) \{'
            r'(?P<leo>.*?)\} else \{(?P<snow>.*?)\}', block.group("body"), re.S,
        )
        self.assertIsNotNone(modes)
        leo = re.search(r'unless \$arch =~ /([^/]+)/;', modes.group("leo"))
        snow = re.search(r'unless \$arch =~ /([^/]+)/;', modes.group("snow"))
        self.assertEqual(leo.group(1), "64")
        self.assertEqual(snow.group(1), "ppc64")
        arches = ("ppc", "ppc64", "i386", "x86_64")
        self.assertEqual([a for a in arches if not re.search(snow.group(1), a)],
                         ["ppc", "i386", "x86_64"])
        self.assertEqual([a for a in arches if not re.search(leo.group(1), a)],
                         ["ppc", "i386"])
        self.assertIn('$ENV{CFLAGS}="-Wall -Wformat-security -ggdb3 -pipe -Os $arch_flags_exec";', source)
        self.assertIn('$ENV{OBJCFLAGS}="$ENV{CFLAGS}";', source)
        self.assertIn('$ENV{LDFLAGS}="-L$ENV{DSTROOT}$prefix/lib -L$prefix/lib -pipe $arch_flags_exec";', source)

    def test_mesa_demo_slices_match_executable_policy(self):
        source = WORKING.read_text()
        block = re.search(r'sub lipoexec \{(.*?)\n\}', source, re.S)
        self.assertIsNotNone(block)
        leo, snow = block.group(1).split('    } else {', 1)
        self.assertIn('lipo -remove x86_64', leo)
        self.assertIn('lipo -remove ppc64', leo)
        self.assertIn(NEW_LIPO, snow)
        self.assertNotRegex(snow, r'\b-remove ppc\b')
        for demo in ("glxgears", "glxinfo"):
            self.assertIn('lipoexec("progs/xdemos/' + demo + '");', source)


if __name__ == "__main__":
    unittest.main()
