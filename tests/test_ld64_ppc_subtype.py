"""Source-only regression for ld64's order-independent PPC subtype selection."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get('PPC_SOURCE_ROOT', Path(__file__).resolve().parents[1]))
REL = Path('ld64-95.2.12/src/ld/MachOReaderRelocatable.hpp')
PRISTINE = ROOT / 'src/releases/10.6.8' / REL
ACTIVE = ROOT / 'src/powerpc' / REL
PATCH = ROOT / 'patches/ld64-95.2.12-ppc-subtype.patch'
META = ROOT / 'patches/ld64-95.2.12-ppc-subtype.json'
OLD = '''    case CPU_SUBTYPE_POWERPC_7400:
    case CPU_SUBTYPE_POWERPC_7450:
        if ( fCpuConstraint == CPU_SUBTYPE_POWERPC_970 )
            return fCpuConstraint;
        break;'''
NEW = '''    case CPU_SUBTYPE_POWERPC_7400:
        if ( fCpuConstraint == CPU_SUBTYPE_POWERPC_7450 ||
             fCpuConstraint == CPU_SUBTYPE_POWERPC_970 )
            return fCpuConstraint;
        break;
    case CPU_SUBTYPE_POWERPC_7450:
        if ( fCpuConstraint == CPU_SUBTYPE_POWERPC_970 )
            return fCpuConstraint;
        break;'''


def ppc_constraint_cases(source):
    """Read comparisons from the source switch; never execute linker code."""
    body = source.split('uint32_t Reader<ppc>::updateCpuConstraint(uint32_t previous)', 1)[1]
    body = body.split('uint32_t Reader<arm>::updateCpuConstraint', 1)[0]
    cases = {}
    for match in re.finditer(r'case CPU_SUBTYPE_POWERPC_(\w+):([\s\S]*?)(?=\n\s*case CPU_SUBTYPE_POWERPC_|\n\s*default:)', body):
        cases[match.group(1)] = match.group(2)
    return cases


def step(cases, previous, incoming):
    block = cases[previous]
    if 'return fCpuConstraint;' in block and 'if (' not in block:
        return incoming
    choices = re.findall(r'fCpuConstraint == CPU_SUBTYPE_POWERPC_(\w+)', block)
    return incoming if incoming in choices else previous


class Ld64PpcSubtypeTests(unittest.TestCase):
    def test_exact_mutation_and_provenance(self):
        pristine = PRISTINE.read_text()
        active = ACTIVE.read_text()
        raw = PRISTINE.read_bytes()
        blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        self.assertEqual(blob, 'e57631322cdfe1dab3cc739da999c87acc665b49')
        self.assertEqual(pristine.count(OLD), 1)
        self.assertEqual(active, pristine.replace(OLD, NEW))
        expected = ''.join(difflib.unified_diff(
            pristine.splitlines(keepends=True), active.splitlines(keepends=True),
            fromfile='a/src/powerpc/' + str(REL),
            tofile='b/src/powerpc/' + str(REL)))
        self.assertEqual(PATCH.read_text(), expected)
        meta = json.loads(META.read_text())
        self.assertEqual(meta['upstream_tree_sha'], '6eddbd84730dc25fb0e273d21dc60b484cb2a6a1')
        self.assertEqual(meta['changed_files'], ['src/ld/MachOReaderRelocatable.hpp'])

    def test_7400_then_7450_and_reverse_produce_7450(self):
        cases = ppc_constraint_cases(ACTIVE.read_text())
        self.assertEqual(step(cases, '7400', '7450'), '7450')
        self.assertEqual(step(cases, '7450', '7400'), '7450')
        self.assertEqual(step(cases, '7400', '970'), '970')
        self.assertEqual(step(cases, '7450', '970'), '970')
        self.assertEqual(step(cases, '750', '7400'), '7400')
        self.assertEqual(step(cases, 'ALL', '7450'), '7450')

    def test_constraint_reaches_ppc_macho_header(self):
        linker = (ROOT / 'src/powerpc/ld64-95.2.12/src/ld/ld.cpp').read_text()
        writer = (ROOT / 'src/powerpc/ld64-95.2.12/src/ld/MachOWriterExecutable.hpp').read_text()
        self.assertIn('reader->updateCpuConstraint(fCurrentCpuConstraint)', linker)
        self.assertIn('header.set_cpusubtype(fWriter.fCpuConstraint);', writer)


if __name__ == '__main__':
    unittest.main()
