import difflib
import hashlib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = Path('eap8021x-100.1/eapolclient.tproj/Makefile')
PRISTINE = ROOT / 'src/releases/10.6.8' / COMPONENT
WORKING = ROOT / 'src/powerpc' / COMPONENT
PATCH = ROOT / 'patches/eap8021x-100.1-ppc-wireless-test.patch'
APPLE_BLOB = '06e3599b5d3c7b0e09575ddc5e44855611d46143'


def recipe(text, target):
    match = re.search(r'^' + re.escape(target) + r':[^\n]*\n(\t[^\n]+)', text, re.M)
    if match is None:
        raise AssertionError(f'missing {target} recipe')
    return match.group(1)


class EAP8021XWirelessSourceTests(unittest.TestCase):
    def test_exact_delta_from_pristine_apple_release(self):
        pristine = PRISTINE.read_bytes()
        working = WORKING.read_bytes()
        blob = b'blob ' + str(len(pristine)).encode() + b'\0' + pristine
        self.assertEqual(hashlib.sha1(blob).hexdigest(), APPLE_BLOB)
        path = 'src/powerpc/' + str(COMPONENT)
        expected = ''.join(difflib.unified_diff(
            pristine.decode().splitlines(keepends=True),
            working.decode().splitlines(keepends=True),
            fromfile='a/' + path, tofile='b/' + path))
        self.assertEqual(PATCH.read_text(), expected)

    def test_desktop_diagnostic_restores_ppc_slice(self):
        pristine = PRISTINE.read_text()
        working = WORKING.read_text()
        old = recipe(pristine, 'wireless')
        new = recipe(working, 'wireless')
        self.assertEqual(re.findall(r'-arch\s+(\w+)', old), ['i386'])
        self.assertEqual(re.findall(r'-arch\s+(\w+)', new), ['i386', 'ppc'])
        self.assertEqual(new.replace(' -arch ppc', ''), old)
        self.assertEqual(recipe(working, 'wireless_p'), recipe(pristine, 'wireless_p'))


if __name__ == '__main__':
    unittest.main()
