"""Source-only guards for the X11proto PPC32 architecture correction."""

import subprocess
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("X11proto-40.5/build")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/X11proto-40.5-ppc32-exec-arch.patch"
MANIFEST = ROOT / "patches/X11proto-40.5-ppc32-exec-arch.json"
OLD_FLAGS = '            $arch_flags_exec .= " -arch $arch " unless $arch =~ /ppc/;'
NEW_FLAGS = '            $arch_flags_exec .= " -arch $arch " unless $arch =~ /ppc64/;'
OLD_LIPO = '        sys_print_nodie("lipo $fname -verify_arch ppc && lipo -remove ppc -output $fname $fname");'
NEW_LIPO = '        sys_print_nodie("lipo $fname -verify_arch ppc64 && lipo -remove ppc64 -output $fname $fname");'


class X11protoPPC32SourceTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(upstream.count(OLD_FLAGS), 1)
        self.assertEqual(upstream.count(OLD_LIPO), 1)
        self.assertEqual(working, upstream.replace(OLD_FLAGS, NEW_FLAGS, 1).replace(OLD_LIPO, NEW_LIPO, 1))
        result = subprocess.run(
            ["diff", "-u", "--label", "a/src/powerpc/" + str(RELATIVE),
             "--label", "b/src/powerpc/" + str(RELATIVE), str(UPSTREAM), str(WORKING)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(PATCH.read_text(), result.stdout)
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["upstream_commit"], "9d047a918fc92fd94f44ebe866c3416039ab3483")
        self.assertEqual(manifest["source_tree_sha"], "28806cc1040dbb12513661ba2c8c5eda292bf091")

    def test_ppc32_flags_and_helper_slices(self):
        working = WORKING.read_text()
        block = re.search(
            r'if\(\$ENV\{MACOSFORGE_RELEASE\} eq "YES"\) \{'
            r'(?P<release>.*?)\} else \{(?P<ordinary>.*?)\}', working, re.S,
        )
        self.assertIsNotNone(block)
        release_filter = re.search(r'unless \$arch =~ /([^/]+)/;', block.group("release"))
        ordinary_filter = re.search(r'unless \$arch =~ /([^/]+)/;', block.group("ordinary"))
        self.assertEqual(release_filter.group(1), "64")
        self.assertEqual(ordinary_filter.group(1), "ppc64")
        selected = lambda pattern: [a for a in ("ppc", "ppc64", "i386", "x86_64") if not re.search(pattern, a)]
        self.assertEqual(selected(release_filter.group(1)), ["ppc", "i386"])
        self.assertEqual(selected(ordinary_filter.group(1)), ["ppc", "i386", "x86_64"])
        self.assertIn('$ENV{CFLAGS}="-D__DEBUG__ -ggdb3 -Os -pipe $arch_flags_exec', working)
        self.assertIn('$ENV{LDFLAGS}="-pipe $arch_flags_exec";', working)
        self.assertIn('set_arch_exec();', working)
        lipoexec = re.search(r'sub lipoexec \{(.*?)\n\}', working, re.S)
        self.assertIsNotNone(lipoexec)
        release, ordinary = lipoexec.group(1).split('    } else {', 1)
        self.assertIn('lipo -remove x86_64', release)
        self.assertIn('lipo -remove ppc64', release)
        self.assertIn(NEW_LIPO.strip(), ordinary)
        self.assertNotRegex(ordinary, r'\b-remove ppc\b')
        for helper in ("fc-cache", "fc-cat", "fc-list", "fc-match"):
            self.assertIn('lipoexec("$ENV{DSTROOT}$prefix/bin/' + helper + '");', working)


if __name__ == "__main__":
    unittest.main()
