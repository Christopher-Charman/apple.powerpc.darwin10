"""Source checks for DTrace's PowerPC architecture path and project targets."""
import difflib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = 'dtrace-78'
WORKING = ROOT / 'src/powerpc' / COMPONENT
UPSTREAM = ROOT / 'src/releases/10.6.8' / COMPONENT
PRODUCTS = ('dtrace', 'ctf', 'elf', 'libdtrace', 'plockstat',
            'ctfmerge', 'ctfdump', 'dwarf', 'ctfconvert')


class DTracePowerPCArchitectureTests(unittest.TestCase):
    def test_architecture_names_and_host_mapping(self):
        header = (WORKING / 'head/arch.h').read_text()
        for name, cpu in (('PPC_STRING', 'CPU_TYPE_POWERPC'),
                          ('PPC64_STRING', 'CPU_TYPE_POWERPC64')):
            self.assertRegex(header, r'case ' + cpu + r':\s+return ' + name + r';')
            self.assertRegex(header, r'strcmp\(string, ' + name + r'\)\)\s+return ' + cpu + r';')
        self.assertRegex(header, r'#if defined\(__ppc64__\)\s+#define host_arch CPU_TYPE_POWERPC64\s+#elif defined\(__ppc__\)\s+#define host_arch CPU_TYPE_POWERPC')
        self.assertIn('case CPU_TYPE_POWERPC64:', header)
        options = (WORKING / 'libdtrace/dt_options.c').read_text()
        self.assertRegex(options, r'case CPU_TYPE_POWERPC:\s+case CPU_TYPE_POWERPC64:\s+dtp->dt_arch = arch;')
        cli = (WORKING / 'cmd/dtrace_1.c').read_text()
        self.assertIn('target_arch = arch_for_string(arch_string);', cli)
        self.assertIn('string_for_arch(compiler_arch)', cli)
        self.assertNotIn('string_for_arch(target_arch)', cli)
        self.assertIn('[-arch ppc|ppc64|i386|x86_64]', cli)
        toolchain = (ROOT / 'src/powerpc/cctools-750/libstuff/arch.c').read_text()
        self.assertIn('"ppc64",     CPU_TYPE_POWERPC64', toolchain)
        self.assertIn('"ppc",    CPU_TYPE_POWERPC', toolchain)

    def test_original_snow_targets_still_allow_ppc(self):
        project = (WORKING / 'dtrace.xcodeproj/project.pbxproj').read_text()
        self.assertEqual(project.count('VALID_ARCHS = "ppc armv6 i386 x86_64";'), 2)
        entries = re.findall(r'/\* (Debug|Release) \*/ = \{\s+isa = XCBuildConfiguration;\s+buildSettings = \{(.*?)\};\s+name = \1;', project, re.S)
        for product in PRODUCTS:
            matching = [(name, settings) for name, settings in entries if 'PRODUCT_NAME = %s;' % product in settings
                        and re.search(r'VALID_ARCHS = "[^"]*\bppc\b[^"]*";', settings)]
            self.assertEqual(sorted(name for name, _ in matching), ['Debug', 'Release'], product)
        original = (UPSTREAM / 'dtrace.xcodeproj/project.pbxproj').read_text()
        self.assertEqual(original.count('VALID_ARCHS = "armv6 i386 x86_64";'), 2)
        self.assertEqual(original.count('VALID_ARCHS = "x86_64 i386";'), 16)
        self.assertEqual(original.count('VALID_ARCHS = "i386 x86_64";'), 2)
        # This guard originally required the entire project file to equal the
        # architecture-only delta. Later source restoration legitimately adds
        # the missing Leopard PPC libdtrace/Scanalyzer objects, so preserve the
        # architecture contract without forbidding those implementation objects.
        self.assertNotIn('VALID_ARCHS = "armv6 i386 x86_64";', project)
        self.assertNotIn('VALID_ARCHS = "x86_64 i386";', project)
        self.assertNotIn('VALID_ARCHS = "i386 x86_64";', project)
        self.assertIn('18D79D590B2E5916005BEE83 /* libscanalyzer.a */', project)


    def test_cli_propagates_resolved_architecture_exactly(self):
        upstream = (UPSTREAM / 'cmd/dtrace_1.c').read_text()
        working = (WORKING / 'cmd/dtrace_1.c').read_text()
        expected = upstream.replace(
            '[-arch i386|x86_64]',
            '[-arch ppc|ppc64|i386|x86_64]',
            1,
        ).replace(
            'string_for_arch(target_arch)',
            'string_for_arch(compiler_arch)',
            1,
        )
        self.assertEqual(working, expected)
        self.assertIn(
            'cpu_type_t compiler_arch = (target_arch == CPU_TYPE_ANY) ? current_kernel_arch() : target_arch;',
            working,
        )
        self.assertIn(
            'dtrace_setopt(g_dtp, "arch", string_for_arch(compiler_arch));',
            working,
        )

        patch = ROOT / 'patches/dtrace-78-ppc-cli-arch.patch'
        expected_patch = ''.join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile='a/src/powerpc/dtrace-78/cmd/dtrace_1.c',
            tofile='b/src/powerpc/dtrace-78/cmd/dtrace_1.c',
        ))
        self.assertEqual(patch.read_text(), expected_patch)

        manifest = json.loads(
            (ROOT / 'patches/dtrace-78-ppc-cli-arch.json').read_text()
        )
        self.assertEqual(
            manifest['upstream_commit'],
            'c8b7c37bb70a599d0f5d4ef7c839eed256dabd1b',
        )
        self.assertEqual(
            manifest['release_tree_sha'],
            'd527587ed4a94eae4ecce9ad005d5cbeab3b9f20',
        )
        self.assertEqual(
            manifest['behavior']['libdtrace_architecture_source'],
            'compiler_arch',
        )

    def test_resolved_architecture_reaches_process_spawn_preference(self):
        options = (WORKING / 'libdtrace/dt_options.c').read_text()
        proc = (WORKING / 'libdtrace/dt_proc.c').read_text()
        libproc = (WORKING / 'libproc/libproc.m').read_text()
        self.assertRegex(
            options,
            r'case CPU_TYPE_POWERPC:\s+case CPU_TYPE_POWERPC64:\s+dtp->dt_arch = arch;',
        )
        self.assertIn(
            'Pcreate(file, argv, &err, NULL, 0, dtp->dt_arch)',
            proc,
        )
        self.assertIn(
            'posix_spawnattr_setbinpref_np(&attr, 1, &arch, NULL)',
            libproc,
        )


if __name__ == '__main__':
    unittest.main()
