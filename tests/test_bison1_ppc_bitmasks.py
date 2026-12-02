"""Source-only guard for Bison 1.28's PPC 32-bit bitset masks."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get('PPC_SOURCE_ROOT', Path(__file__).resolve().parents[1]))
REL = Path('bison1-1/bison/src')
PATCH = ROOT / 'patches/bison1-1-ppc-unsigned-bitmasks.patch'
MANIFEST = ROOT / 'patches/bison1-1-ppc-unsigned-bitmasks.json'
CHANGES = {
    'machine.h': ('(1<<((i) % BITS_PER_WORD))', '(1U<<((i) % BITS_PER_WORD))', 3),
    'closure.c': ('(1 << b)', '(1U << b)', 2),
}


class Bison1UnsignedBitmaskTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        expected_patch = ''
        for name, (old_mask, new_mask, count) in CHANGES.items():
            upstream = (ROOT / 'src/releases/10.6.8' / REL / name).read_text()
            working = (ROOT / 'src/powerpc' / REL / name).read_text()
            self.assertEqual(upstream.count(old_mask), count)
            self.assertEqual(working, upstream.replace(old_mask, new_mask))
            expected_patch += ''.join(difflib.unified_diff(
                upstream.splitlines(keepends=True),
                working.splitlines(keepends=True),
                fromfile='a/src/powerpc/' + str(REL / name),
                tofile='b/src/powerpc/' + str(REL / name),
            ))
        self.assertEqual(PATCH.read_text(), expected_patch)
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest['upstream_commit'], 'e31e1bcdfe846299bd924ca6535701534396e11d')
        self.assertEqual(manifest['release_tree_sha'], 'b9ac0e7d2cf327bb0be77e0bc205ed112e1e17d6')

    def test_all_high_bit_masks_use_unsigned_32_bit_words(self):
        machine = (ROOT / 'src/powerpc' / REL / 'machine.h').read_text()
        closure = (ROOT / 'src/powerpc' / REL / 'closure.c').read_text()
        self.assertIn('#define\tBITS_PER_WORD\t32', machine)
        self.assertEqual(machine.count('(1U<<((i) % BITS_PER_WORD))'), 3)
        self.assertEqual(closure.count('(1U << b)'), 2)
        self.assertIn('static unsigned *ruleset;', closure)
        self.assertIn('register unsigned cword;', closure)
        self.assertIn('register unsigned word;', closure)
        self.assertNotIn('(1 << b)', closure)


if __name__ == '__main__':
    unittest.main()
