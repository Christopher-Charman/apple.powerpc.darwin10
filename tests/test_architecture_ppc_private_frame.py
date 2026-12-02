"""Source-only checks for the PowerPC private nested frame helper."""

import difflib
import hashlib
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get('PPC_ARCHITECTURE_TEST_ROOT', Path(__file__).resolve().parents[1]))
RELATIVE_HEADER = Path('src/powerpc/architecture-258/ppc/asm_help.h')
RELEASE = ROOT / 'src/releases/10.6.8/architecture-258/ppc/asm_help.h'
WORK = ROOT / RELATIVE_HEADER
PATCH = ROOT / 'patches/architecture-258-ppc-private-frame.patch'
APPLE_BLOB = 'b04565580c801d9225599cd66d704ae25c59a74f'
NOTICE = ("/*\n"
          " * Modified 2026-12-02 for PowerPC Darwin 10.6.8 restoration:\n"
          " * Correct P_NESTED's local frame-size argument.\n"
          " */\n")


def macro(source, name):
    lines = source.splitlines()
    prefix = re.compile(r'^#define\s+' + re.escape(name) + r'\(([^)]*)\)')
    for index, line in enumerate(lines):
        found = prefix.match(line)
        if found:
            body = [line]
            while body[-1].endswith('\\'):
                index += 1
                body.append(lines[index])
            return [part.strip() for part in found.group(1).split(',')], '\n'.join(body)
    raise AssertionError('missing macro ' + name)


class PrivateNestedFrameSourceTests(unittest.TestCase):
    def test_exact_apple_delta_and_unchanged_release(self):
        release_bytes = RELEASE.read_bytes()
        blob = b'blob ' + str(len(release_bytes)).encode() + b'\0' + release_bytes
        self.assertEqual(hashlib.sha1(blob).hexdigest(), APPLE_BLOB)
        release = release_bytes.decode()
        self.assertEqual(release.count('BUILD_FRAME(locavarsize, maxargsout, grfsaved, fpfsaved)'), 1)
        self.assertEqual(release.count(' * @APPLE_LICENSE_HEADER_END@\n */\n'), 1)
        corrected = release.replace(
            ' * @APPLE_LICENSE_HEADER_END@\n */\n',
            ' * @APPLE_LICENSE_HEADER_END@\n */\n' + NOTICE, 1).replace(
            'BUILD_FRAME(locavarsize, maxargsout, grfsaved, fpfsaved)',
            'BUILD_FRAME(localvarsize, maxargsout, grfsaved, fpfsaved)', 1)
        self.assertEqual(WORK.read_text(), corrected)
        expected_patch = ''.join(difflib.unified_diff(
            release.splitlines(keepends=True), corrected.splitlines(keepends=True),
            fromfile='a/' + str(RELATIVE_HEADER),
            tofile='b/' + str(RELATIVE_HEADER)))
        self.assertEqual(PATCH.read_text(), expected_patch)

    def test_nested_frame_macros_forward_declared_parameters(self):
        source = WORK.read_text()
        for name in ('NESTED', 'P_NESTED'):
            with self.subTest(macro=name):
                parameters, body = macro(source, name)
                call = re.search(r'\bBUILD_FRAME\(([^)]*)\)', body)
                self.assertIsNotNone(call)
                arguments = [part.strip() for part in call.group(1).split(',')]
                self.assertEqual(arguments, parameters[1:])
                self.assertIn('name:', body)
        self.assertNotIn('.globl', macro(source, 'P_NESTED')[1])


if __name__ == '__main__':
    unittest.main()
