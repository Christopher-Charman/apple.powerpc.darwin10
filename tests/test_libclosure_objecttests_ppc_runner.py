"""Source-only guard for libclosure's PowerPC object-test runner."""

import difflib
import hashlib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get('PPC_SOURCE_ROOT', Path(__file__).resolve().parents[1]))
RELATIVE = 'libclosure-38/objectTests/'
PATCH = ROOT / 'patches/libclosure-38-objecttests-ppc-runner.patch'
MANIFEST = ROOT / 'patches/libclosure-38-objecttests-ppc-runner.json'


def git_blob_sha(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


class LibclosureObjectTestsPpcRunner(unittest.TestCase):
    def test_exact_source_delta_and_pristine_hashes(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest['release_tree_sha'], '431a7849ba34cd6526c332fe3fe70d544a405dcb')
        self.assertEqual(manifest['upstream_commit'], 'bbad697601d83d19ecc2a830103409d00c62cd06')
        replacements = {
            'makefile': (
                '\tgcc -fobjc-gc-only -g -arch x86_64 -arch i386 -std=gnu99',
                '\tgcc -fobjc-gc-only -g -arch x86_64 -arch i386 -arch ppc -arch ppc64 -std=gnu99',
            ),
            'testfilerunner.m': (
                '    [pa addPointer: (options & Do64) ? "x86_64" : "i386"];',
                '#if defined(__ppc__) || defined(__ppc64__)\n'
                '    [pa addPointer: (options & Do64) ? "ppc64" : "ppc"];\n'
                '#else\n'
                '    [pa addPointer: (options & Do64) ? "x86_64" : "i386"];\n'
                '#endif',
            ),
        }
        expected_patch = ''
        for name, (old_fragment, new_fragment) in replacements.items():
            path = RELATIVE + name
            pristine = (ROOT / 'src/releases/10.6.8' / path).read_bytes()
            working = (ROOT / 'src/powerpc' / path).read_text()
            old = pristine.decode()
            self.assertEqual(git_blob_sha(pristine), manifest['base_file_shas']['objectTests/' + name])
            self.assertEqual(old.count(old_fragment), 1)
            self.assertEqual(working, old.replace(old_fragment, new_fragment))
            expected_patch += ''.join(difflib.unified_diff(
                old.splitlines(keepends=True), working.splitlines(keepends=True),
                fromfile='a/src/powerpc/' + path,
                tofile='b/src/powerpc/' + path,
            ))
        self.assertEqual(PATCH.read_text(), expected_patch)

    def test_powerpc_architecture_route_is_wired_to_source_only_ci(self):
        runner = (ROOT / 'src/powerpc' / RELATIVE / 'testfilerunner.m').read_text()
        self.assertIn('[pa addPointer:"-arch"];\n#if defined(__ppc__) || defined(__ppc64__)', runner)
        self.assertIn('[pa addPointer: (options & Do64) ? "ppc64" : "ppc"];', runner)
        self.assertIn('#else\n    [pa addPointer: (options & Do64) ? "x86_64" : "i386"];\n#endif', runner)
        recipe = (ROOT / 'src/powerpc' / RELATIVE / 'makefile').read_text()
        self.assertIn('-arch x86_64 -arch i386 -arch ppc -arch ppc64', recipe)
        workflow = (ROOT / '.github/workflows/source-graph.yml').read_text()
        self.assertIn('python3 -m unittest discover -s tests -p "test_libclosure_objecttests_ppc_runner.py" -v', workflow)


if __name__ == '__main__':
    unittest.main()
