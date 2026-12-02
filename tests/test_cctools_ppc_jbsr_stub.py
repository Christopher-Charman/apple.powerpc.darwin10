"""Static regression for the cctools-750 PowerPC JBSR check generator."""
import difflib
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = 'as/ppc-check.c'
ACTIVE = ROOT / 'src/powerpc/cctools-750' / PATH
PRISTINE = ROOT / 'src/releases/10.6.8/cctools-750' / PATH
PATCH = ROOT / 'patches/cctools-750-ppc-jbsr-stub.patch'
META = ROOT / 'patches/cctools-750-ppc-jbsr-stub.json'
BAD = 'printf("_mong_branch_stub");'
GOOD = 'printf("_long_branch_stub");'

class CctoolsPpcJbsrStubTests(unittest.TestCase):
    def test_exact_source_mutation_and_patch(self):
        pristine = PRISTINE.read_text(encoding='utf-8')
        active = ACTIVE.read_text(encoding='utf-8')
        raw = PRISTINE.read_bytes()
        blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        self.assertEqual(blob, '03e9953dff1feb774098347fff15be36af52bf92')
        self.assertEqual(pristine.count(BAD), 1)
        self.assertNotIn(GOOD, pristine)
        self.assertEqual(active, pristine.replace(BAD, GOOD))
        self.assertEqual(active.count(GOOD), 1)
        self.assertNotIn(BAD, active)
        expected = ''.join(difflib.unified_diff(
            pristine.splitlines(keepends=True), active.splitlines(keepends=True),
            fromfile='a/src/powerpc/cctools-750/as/ppc-check.c',
            tofile='b/src/powerpc/cctools-750/as/ppc-check.c'))
        self.assertEqual(PATCH.read_text(encoding='utf-8'), expected)
        meta = json.loads(META.read_text(encoding='utf-8'))
        self.assertEqual(meta['upstream_tree_sha'], 'fd5088e19976086ee468e14f7ac9d99aea9feb67')
        self.assertEqual(meta['changed_files'], [PATH])

    def test_ppc_jbsr_source_contract(self):
        opcode = (ACTIVE.parent / 'ppc-opcode.h').read_text(encoding='utf-8')
        assembler = (ACTIVE.parent / 'ppc.c').read_text(encoding='utf-8')
        linker = (ROOT / 'src/powerpc/cctools-750/ld/ppc_reloc.c').read_text(encoding='utf-8')
        active = ACTIVE.read_text(encoding='utf-8')
        self.assertIn('"jmp",     {{0,0,JBSR}', opcode)
        self.assertIn('case JBSR:', active)
        self.assertIn('PPC_RELOC_JBSR', assembler)
        self.assertIn('PPC_RELOC_JBSR', linker)

if __name__ == '__main__':
    unittest.main()
