"""Static, source-only contract for RubyCocoa's Darwin 10 PPC32 framework."""

import difflib
import hashlib
import os
import re
import unittest
from pathlib import Path


ROOT = Path(os.environ.get('RUBYCOCOA_TEST_ROOT', Path(__file__).resolve().parents[1]))
RELATIVE = Path('RubyCocoa-67.1/RubyCocoa/framework/RubyCocoa.xcodeproj/project.pbxproj')
ORIGINAL = ROOT / 'src/releases/10.6.8' / RELATIVE
WORKING = ROOT / 'src/powerpc' / RELATIVE
PATCH = ROOT / 'patches/RubyCocoa-67.1-ppc32-framework-arch.patch'
MAKEFILE = ROOT / 'src/powerpc/RubyCocoa-67.1/Makefile'
APPLE_BLOB = '6649ffcd741ef6e8c3884a73d685176d0d6d66d0'
TARGET_CONFIGS = {
    'Development': 'FCDF92A10A87E09E0002AD01',
    'Deployment': 'FCDF92A20A87E09E0002AD01',
    'Default': 'FCDF92A30A87E09E0002AD01',
}


class RubyCocoaPPC32FrameworkArchitectureTests(unittest.TestCase):
    def test_apple_blob_and_exact_six_line_source_delta(self):
        original = ORIGINAL.read_bytes()
        blob = b'blob ' + str(len(original)).encode() + b'\0' + original
        self.assertEqual(hashlib.sha1(blob).hexdigest(), APPLE_BLOB)

        expected = original.decode()
        for name, ident in TARGET_CONFIGS.items():
            marker = (f'{ident} /* {name} */ = {{\n'
                      '\t\t\tisa = XCBuildConfiguration;\n'
                      '\t\t\tbuildSettings = {\n')
            self.assertEqual(expected.count(marker), 1)
            expected = expected.replace(
                marker,
                marker + '\t\t\t\tARCHS = ppc;\n'
                + '\t\t\t\tVALID_ARCHS = ppc;\n',
            )
        self.assertEqual(WORKING.read_text(), expected)
        actual_patch = ''.join(difflib.unified_diff(
            original.decode().splitlines(keepends=True),
            expected.splitlines(keepends=True),
            fromfile='a/src/powerpc/' + str(RELATIVE),
            tofile='b/src/powerpc/' + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), actual_patch)

    def test_all_framework_target_configurations_select_ppc32(self):
        source = WORKING.read_text()
        for name, ident in TARGET_CONFIGS.items():
            pattern = (re.escape(ident) + r' /\* ' + name
                       + r' \*/ = \{\s*isa = XCBuildConfiguration;'
                       + r'\s*buildSettings = \{([^}]*)\};')
            match = re.search(pattern, source)
            self.assertIsNotNone(match, name)
            settings = match.group(1)
            self.assertRegex(settings, r'(?m)^\s*ARCHS = ppc;$')
            self.assertRegex(settings, r'(?m)^\s*VALID_ARCHS = ppc;$')
            self.assertNotRegex(settings, r'(?m)^\s*ARCHS = .*?(i386|x86_64|ppc64)')
        self.assertIn('FCDF92A00A87E09E0002AD01 /* Build configuration list for PBXNativeTarget "RubyCocoa" */', source)
        self.assertIn('--build-universal=false', MAKEFILE.read_text())


if __name__ == '__main__':
    unittest.main()
