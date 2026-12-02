import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('scan_ppc_source_guards', str(ROOT / 'tools/scan_ppc_source_guards.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PPCSourceGuardsTests(unittest.TestCase):
    def test_recovered_architecture_guard_evidence(self):
        rows = module.scan()
        self.assertEqual(len(rows), 51)
        self.assertTrue(any('IONDRVFramebuffer.cpp' in row['file'] and row['ppc_mentioned'] for row in rows))
        self.assertTrue(any(row['intel_mentioned'] for row in rows))


class CPANInternalPowerPCFlagsTests(unittest.TestCase):
    """Source-only contract for CPAN's RC_ARCHS to RC_CFLAGS fallback."""

    def test_pristine_release_and_exact_working_diff(self):
        import difflib
        import hashlib

        relative = Path('CPANInternal-62/Makefile')
        pristine = (ROOT / 'src/releases/10.6.8' / relative).read_bytes()
        working = (ROOT / 'src/powerpc' / relative).read_bytes()
        blob = b'blob ' + str(len(pristine)).encode() + b'\0' + pristine
        self.assertEqual(hashlib.sha1(blob).hexdigest(),
                         'b38eb673184e4c9fa648818fa7593ee2d3b708d0')
        path = 'src/powerpc/' + str(relative)
        expected = ''.join(difflib.unified_diff(
            pristine.decode().splitlines(keepends=True),
            working.decode().splitlines(keepends=True),
            fromfile='a/' + path, tofile='b/' + path))
        self.assertEqual((ROOT / 'patches/CPANInternal-62-ppc-arch-flags.patch').read_text(),
                         expected)
        self.assertEqual(expected.count('@@ -'), 1)

    def test_architecture_flags_are_exported_without_overriding_caller(self):
        source = (ROOT / 'src/powerpc/CPANInternal-62/Makefile').read_text()
        predecessor = (ROOT / 'src/powerpc/perl-63/Makefile').read_text()
        fallback = ('ifndef RC_ARCHS\n'
                    'export RC_ARCHS = $(shell arch)\n'
                    'endif\n'
                    'ifndef RC_CFLAGS\n'
                    'export RC_CFLAGS = $(foreach A,$(RC_ARCHS),-arch $(A)) $(RC_NONARCH_CFLAGS)\n'
                    'endif\n')
        self.assertIn(fallback, source)
        self.assertIn('export RC_CFLAGS = $(foreach A,$(RC_ARCHS),-arch $(A)) $(RC_NONARCH_CFLAGS)', predecessor)
        self.assertLess(source.index(fallback), source.index('# set up ARCHFLAGS'))
        self.assertIn('ARCHFLAGS = $(RC_CFLAGS)', source)
        self.assertNotIn('ifndef RC_CFLAGS', (ROOT / 'src/releases/10.6.8/CPANInternal-62/Makefile').read_text())

    def test_xs_module_configuration_consumes_exported_flags(self):
        maker = (ROOT / 'src/powerpc/CPANInternal-62/add_rc_constants.pl').read_text()
        pathtools = (ROOT / 'src/powerpc/CPANInternal-62/PathTools/Build.PL').read_text()
        version = (ROOT / 'src/powerpc/CPANInternal-62/PatchFiles/version.diff').read_text()
        self.assertIn('$ENV{RC_CFLAGS} $optFlags', maker)
        self.assertIn('$ENV{RC_CFLAGS} $dlib->{OTHERLDFLAGS}', maker)
        self.assertIn('split " ", $ENV{RC_CFLAGS}', pathtools)
        self.assertIn(r'extra_compiler_flags => \@compiler_flags', pathtools)
        self.assertIn(r'extra_linker_flags => \@linker_flags', pathtools)
        self.assertIn('+    extra_compiler_flags => "$ENV{RC_CFLAGS} -Os"', version)
        self.assertIn('+    extra_linker_flags => $ENV{RC_CFLAGS}', version)


class IOGraphicsClamshellTests(unittest.TestCase):
    """Source-only PPC PMU result declaration and exact Apple delta."""

    def test_pristine_snapshot_and_exact_working_diff(self):
        import difflib
        import hashlib

        relative = Path('IOGraphics-392.1/IOGraphicsFamily/IOFramebuffer.cpp')
        pristine = (ROOT / 'src/releases/10.6.8' / relative).read_bytes()
        working = (ROOT / 'src/powerpc' / relative).read_bytes()
        blob = b'blob ' + str(len(pristine)).encode() + b'\0' + pristine
        self.assertEqual(hashlib.sha1(blob).hexdigest(),
                         '61909b23a44d09f5e84a84360e1a3eff5284c94c')
        old = b'    ret = ApplePMUSendMiscCommand(readExtSwitches, 0, NULL, &iLen, &bootEnvIntData[0]);'
        new = b'    IOReturn ret = ApplePMUSendMiscCommand(readExtSwitches, 0, NULL, &iLen, &bootEnvIntData[0]);'
        self.assertEqual(pristine.count(old), 1)
        self.assertEqual(working, pristine.replace(old, new))
        path = 'src/powerpc/' + str(relative)
        expected = ''.join(difflib.unified_diff(
            pristine.decode().splitlines(keepends=True),
            working.decode().splitlines(keepends=True),
            fromfile='a/' + path, tofile='b/' + path))
        self.assertEqual((ROOT / 'patches/IOGraphics-392.1-ppc-clamshell-ret.patch').read_text(),
                         expected)
        self.assertEqual(expected.count('@@ -'), 1)

    def test_ppc_branch_uses_declared_result(self):
        source = (ROOT / 'src/powerpc/IOGraphics-392.1/IOGraphicsFamily/IOFramebuffer.cpp').read_text()
        function = source.split('void IOFramebuffer::readClamshellState()', 1)[1].split(
            'extern "C" IOReturn\nIOGetHardwareClamshellState', 1)[0]
        ppc = function.split('#if __ppc__', 1)[1].split('#elif defined(__i386__) || defined(__x86_64__)', 1)[0]
        self.assertIn('IOReturn ret = ApplePMUSendMiscCommand(', ppc)
        self.assertIn('if (kIOReturnSuccess == ret)', ppc)
        self.assertLess(ppc.index('IOReturn ret ='), ppc.index('if (kIOReturnSuccess == ret)'))
        self.assertIn('gIOFBLastClamshellState = bootEnvIntData[0];', ppc)


class BootpUnalignedOptionsTests(unittest.TestCase):
    """Source-only guard for byte-packed DHCP option reads on PowerPC."""

    def test_pristine_apple_blob_and_exact_working_patch(self):
        import difflib
        import hashlib

        relative = Path('bootp-198.2/bootplib/dhcp_options.c')
        pristine = (ROOT / 'src/releases/10.6.8' / relative).read_bytes()
        working = (ROOT / 'src/powerpc' / relative).read_bytes()
        blob = b'blob ' + str(len(pristine)).encode() + b'\0' + pristine
        self.assertEqual(hashlib.sha1(blob).hexdigest(),
                         '87b80efeb0a89ed156f0358ee53b45c847da466b')
        path = 'src/powerpc/' + str(relative)
        expected = ''.join(difflib.unified_diff(
            pristine.decode().splitlines(keepends=True),
            working.decode().splitlines(keepends=True),
            fromfile='a/' + path, tofile='b/' + path))
        patch = (ROOT / 'patches/bootp-198.2-ppc-unaligned-options.patch')
        self.assertEqual(patch.read_text(), expected)
        self.assertEqual(expected.count('@@ -'), 2)

    def test_numeric_wire_reads_use_aligned_locals_and_length_checks(self):
        source = (ROOT / 'src/powerpc/bootp-198.2/bootplib/dhcp_options.c').read_text()
        formatter = source.split('dhcptype_fprint_simple(FILE * f,', 1)[1].split(
            '\nvoid\ndhcptype_print_simple(', 1)[0]
        self.assertIn('return (option + OPTION_OFFSET);', source)
        self.assertIn('option = opt + OPTION_OFFSET;', source)
        self.assertIn('#include <string.h>', source)
        self.assertEqual(formatter.count('if (option_len < sizeof(value))'), 2)
        self.assertEqual(formatter.count('memcpy(&value, option, sizeof(value));'), 2)
        self.assertIn('ntohs(value)', formatter)
        self.assertIn('ntohl(value)', formatter)
        self.assertNotIn('*((uint16_t *)option)', formatter)
        self.assertNotIn('*((uint32_t *)option)', formatter)


class CopyfilePPC32SymlinkSizeTests(unittest.TestCase):
    """Source-only guard for off_t to size_t narrowing in symlink copy."""

    def test_pristine_apple_blob_and_exact_working_patch(self):
        import difflib
        import hashlib

        relative = Path('copyfile-66.1/copyfile.c')
        pristine = (ROOT / 'src/releases/10.6.8' / relative).read_bytes()
        working = (ROOT / 'src/powerpc' / relative).read_bytes()
        blob = b'blob ' + str(len(pristine)).encode() + b'\0' + pristine
        self.assertEqual(hashlib.sha1(blob).hexdigest(),
                         '6834f59d809f5e8989510fb96a683abc927e1008')
        old = b'if ((size_t)s->sb.st_size > SIZE_T_MAX) {'
        new = (b'if (s->sb.st_size < 0 || '
               b'(uint64_t)s->sb.st_size >= (uint64_t)SIZE_T_MAX) {')
        self.assertEqual(pristine.count(old), 1)
        self.assertEqual(working, pristine.replace(old, new))
        path = 'src/powerpc/' + str(relative)
        expected = ''.join(difflib.unified_diff(
            pristine.decode().splitlines(keepends=True),
            working.decode().splitlines(keepends=True),
            fromfile='a/' + path, tofile='b/' + path))
        self.assertEqual((ROOT / 'patches/copyfile-66.1-ppc32-symlink-size.patch').read_text(),
                         expected)
        self.assertEqual(expected.count('@@ -'), 1)

    def test_ppc32_size_boundary_and_ppc64_preservation(self):
        source = (ROOT / 'src/powerpc/copyfile-66.1/copyfile.c').read_text()
        guard = ('s->sb.st_size < 0 || '
                 '(uint64_t)s->sb.st_size >= (uint64_t)SIZE_T_MAX')
        self.assertIn('if (' + guard + ') {', source)
        self.assertLess(source.index(guard),
                        source.index('size_t sz = (size_t)s->sb.st_size + 1;'))
        size32_max = (1 << 32) - 1
        self.assertFalse(size32_max - 1 >= size32_max)
        self.assertTrue(size32_max >= size32_max)
        self.assertTrue(size32_max + 1 >= size32_max)
        self.assertFalse(((size32_max + 1) & size32_max) > size32_max)
        size64_max = (1 << 64) - 1
        self.assertFalse(((1 << 63) - 1) >= size64_max)


if __name__ == '__main__':
    unittest.main()
