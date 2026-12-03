"""Source-only regression checks for kextload's Intel KEXT telemetry gate."""

import difflib
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
REL = Path('src/powerpc/kext_tools-180.2.1/kextload_main.h')
ACTIVE = ROOT / REL
PRISTINE = ROOT / 'src/releases/10.6.8/kext_tools-180.2.1/kextload_main.h'
PREDECESSOR = ROOT / 'src/releases/10.6/kext_tools-177/kextload_main.h'
SOURCE = ROOT / 'src/powerpc/kext_tools-180.2.1/kextload_main.c'
PATCH = ROOT / 'patches/kext_tools-180.2.1-ppc-kextload-telemetry.patch'
FLAG = 'LOG_32BIT_KEXT_LOAD_INFO_8980953'


def telemetry_enabled(header, architecture, embedded=False):
    """Interpret only the simple source #if that defines this telemetry flag."""
    match = re.search(r'#if ([^\n]+)\n\s*#define ' + FLAG, header)
    if not match:
        raise AssertionError('telemetry definition has no adjacent #if')
    expression = match.group(1)
    expression = re.sub(
        r'defined\((\w+)\)',
        lambda found: '1' if found.group(1) == architecture else '0',
        expression,
    )
    expression = expression.replace('TARGET_OS_EMBEDDED', str(int(embedded)))
    if not re.fullmatch(r'[01()!&| ]+', expression):
        raise AssertionError('unexpected preprocessor expression: ' + expression)
    expression = expression.replace('&&', ' and ').replace('||', ' or ')
    expression = expression.replace('!', ' not ')
    return bool(eval(expression, {'__builtins__': {}}, {}))


class KextloadTelemetrySourceTest(unittest.TestCase):
    def test_exact_patch_against_immutable_apple_release(self):
        old = PRISTINE.read_text()
        new = ACTIVE.read_text()
        path = REL.as_posix()
        expected = 'diff --git a/{0} b/{0}\n'.format(path) + ''.join(
            difflib.unified_diff(
                old.splitlines(keepends=True), new.splitlines(keepends=True),
                fromfile='a/' + path, tofile='b/' + path,
            )
        )
        self.assertEqual(PATCH.read_text(), expected)
        self.assertEqual(old.count('#define ' + FLAG), 1)
        self.assertNotIn(FLAG, PREDECESSOR.read_text())

    def test_desktop_architecture_matrix(self):
        old = PRISTINE.read_text()
        new = ACTIVE.read_text()
        for architecture in ('__ppc__', '__ppc64__', '__arm__'):
            with self.subTest(architecture=architecture):
                self.assertTrue(telemetry_enabled(old, architecture))
                self.assertFalse(telemetry_enabled(new, architecture))
        for architecture in ('__i386__', '__x86_64__'):
            with self.subTest(architecture=architecture):
                self.assertTrue(telemetry_enabled(new, architecture))
                self.assertFalse(telemetry_enabled(new, architecture, embedded=True))

    def test_original_intel_probe_is_only_used_under_flag(self):
        source = SOURCE.read_text()
        self.assertIn('strcmp(arches[i]->name, "x86_64") == 0', source)
        self.assertIn('com.apple.kextload.32bitkext.path', source)
        self.assertGreaterEqual(source.count('#ifdef ' + FLAG), 5)


if __name__ == '__main__':
    unittest.main()
