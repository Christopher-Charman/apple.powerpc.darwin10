"""Static source regression for Apple's PowerPC DTrace ISA restoration."""
import difflib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKING = ROOT / 'src/powerpc/dtrace-78'
RELEASE = ROOT / 'src/releases/10.6.8/dtrace-78'

CHANGES = {
    'darwin_shim.c': (
        '#if defined(__i386__)\n\t\tstrlcpy( buf, "x86", count );',
        '#if defined(__ppc64__)\n\t\tstrlcpy( buf, "ppc64", count );\n'
        '#elif defined(__ppc__)\n\t\tstrlcpy( buf, "ppc", count );\n'
        '#elif defined(__i386__)\n\t\tstrlcpy( buf, "x86", count );',
    ),
    'libdtrace/dt_open.c': (
        '#if defined(__i386__)\n\tif (dt_cpp_add_arg(dtp, "-D__i386__") == NULL)',
        '#if defined(__ppc64__)\n'
        '\tif (dt_cpp_add_arg(dtp, "-D__ppc64__") == NULL)\n'
        '\t\treturn (set_open_errno(dtp, errp, EDT_NOMEM));\n'
        '#elif defined(__ppc__)\n'
        '\tif (dt_cpp_add_arg(dtp, "-D__ppc__") == NULL)\n'
        '\t\treturn (set_open_errno(dtp, errp, EDT_NOMEM));\n'
        '#elif defined(__i386__)\n'
        '\tif (dt_cpp_add_arg(dtp, "-D__i386__") == NULL)',
    ),
}

class DTracePPCISATests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        patches = []
        for rel, (old, new) in CHANGES.items():
            upstream = (RELEASE / rel).read_text()
            working = (WORKING / rel).read_text()
            self.assertEqual(upstream.count(old), 1, rel)
            self.assertEqual(working, upstream.replace(old, new, 1), rel)
            patches.append(''.join(difflib.unified_diff(
                upstream.splitlines(keepends=True),
                working.splitlines(keepends=True),
                fromfile='a/src/powerpc/dtrace-78/' + rel,
                tofile='b/src/powerpc/dtrace-78/' + rel,
            )))
        self.assertEqual((ROOT / 'patches/dtrace-78-ppc-isa.patch').read_text(), ''.join(patches))

    def test_predecessor_semantics_and_apple_scope(self):
        shim = (WORKING / 'darwin_shim.c').read_text()
        opened = (WORKING / 'libdtrace/dt_open.c').read_text()
        self.assertIn('case SI_ISALIST:', shim)
        self.assertIn('#if defined(__ppc64__)\n\t\tstrlcpy( buf, "ppc64", count );', shim)
        self.assertIn('#elif defined(__ppc__)\n\t\tstrlcpy( buf, "ppc", count );', shim)
        self.assertIn('#if defined(__ppc64__)\n\tif (dt_cpp_add_arg(dtp, "-D__ppc64__")', opened)
        self.assertIn('#elif defined(__ppc__)\n\tif (dt_cpp_add_arg(dtp, "-D__ppc__")', opened)
        self.assertIn('#else  /* is Apple Mac OS X */', opened)
        link = ROOT / 'src/powerpc/dtrace-78/libdtrace/dt_link.c'
        if link.exists():
            text = link.read_text()
            self.assertLess(text.index('#if defined(__APPLE__)'), text.index('#else\n\n#define ELF_TARGET_ALL'))
            self.assertGreater(text.index('#error unknown ISA'), text.index('#else\n\n#define ELF_TARGET_ALL'))

    def test_provenance_pins(self):
        manifest = json.loads((ROOT / 'patches/dtrace-78-ppc-isa.json').read_text())
        self.assertEqual(manifest['upstream_commit'], 'c8b7c37bb70a599d0f5d4ef7c839eed256dabd1b')
        self.assertEqual(manifest['donor_commit'], 'cbd060d9143f5f9164b4d1fc772a900ad3b5342d')
        self.assertEqual(manifest['release_blobs'], {
            'darwin_shim.c': 'a25376458482c968a5e471b6cccb0fec08de5c6f',
            'libdtrace/dt_open.c': '86e34edd99364f20c59241f8603eff6cd43707f4',
        })

if __name__ == '__main__':
    unittest.main()
