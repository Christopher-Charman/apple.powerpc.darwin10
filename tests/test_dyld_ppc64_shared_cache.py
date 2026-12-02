"""Source-only guard for dyld-132.13 PPC64 shared-cache restoration."""

import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
BASE = ROOT / "src/powerpc/dyld-132.13"
PRISTINE = ROOT / "src/releases/10.6.8/dyld-132.13"
MANIFEST = ROOT / "patches/dyld-132.13-ppc64-shared-cache.json"
PATCH = ROOT / "patches/dyld-132.13-ppc64-shared-cache.patch"


class DyldPPC64SharedCacheTests(unittest.TestCase):
    def test_architecture_and_layout_restored(self):
        arch = (BASE / "launch-cache/Architectures.hpp").read_text()
        layout = (BASE / "launch-cache/MachOLayout.hpp").read_text()
        pristine_arch = (PRISTINE / "launch-cache/Architectures.hpp").read_text()
        pristine_layout = (PRISTINE / "launch-cache/MachOLayout.hpp").read_text()

        self.assertIn("struct ppc64", arch)
        self.assertIn("typedef Pointer64<BigEndian>", arch)
        self.assertNotIn("struct ppc64", pristine_arch)

        self.assertIn("new MachOLayout<ppc64>", layout)
        self.assertIn("MachOLayout<ppc64>::arch()", layout)
        self.assertIn("return CPU_TYPE_POWERPC64;", layout)
        self.assertNotIn("// ignore ppc64 slices", layout)
        self.assertIn(
            "compatibleSubtype(onlyArchs, OSSwapBigToHostInt32(mh->cputype), OSSwapBigToHostInt32(mh->cpusubtype))",
            layout,
        )
        self.assertIn("// ignore ppc64 slices", pristine_layout)
        ppc_branch = layout.split("CPU_TYPE_POWERPC)) {", 1)[1].split("else if", 1)[0]
        self.assertIn("OSSwapBigToHostInt32(mh->cpusubtype)", ppc_branch)
        self.assertNotIn("OSSwapLittleToHostInt32(mh->cpusubtype)", ppc_branch)

    def test_rebaser_and_binder_ppc64_contract(self):
        rebaser = (BASE / "launch-cache/MachORebaser.hpp").read_text()
        binder = (BASE / "launch-cache/MachOBinder.hpp").read_text()
        pristine_rebaser = (PRISTINE / "launch-cache/MachORebaser.hpp").read_text()
        pristine_binder = (PRISTINE / "launch-cache/MachOBinder.hpp").read_text()

        self.assertIn("Rebaser<ppc64>::getArchitecture()", rebaser)
        self.assertIn("void Rebaser<ppc64>::calculateRelocBase()", rebaser)
        self.assertIn("0x100000000ULL", rebaser)
        self.assertIn("Binder<ppc64>::pointerRelocSize()  { return 3; }", binder)
        self.assertIn("Binder<ppc64>::pointerRelocType()  { return GENERIC_RELOC_VANILLA; }", binder)
        self.assertNotIn("Rebaser<ppc64>::getArchitecture()", pristine_rebaser)
        self.assertNotIn("Binder<ppc64>::pointerRelocSize()", pristine_binder)

    def test_generator_restores_ppc64_cache_backend(self):
        source = (BASE / "launch-cache/update_dyld_shared_cache.cpp").read_text()
        pristine = (PRISTINE / "launch-cache/update_dyld_shared_cache.cpp").read_text()

        expected = (
            'SharedCache<ppc64>::arch()',
            'SharedCache<ppc64>::sharedRegionReadOnlyStartAddress()',
            'return 0x7FFF80000000LL;',
            'SharedCache<ppc64>::sharedRegionWritableStartAddress()',
            'return 0x7FFF70000000LL;',
            'SharedCache<ppc64>::sharedRegionReadOnlySize()',
            'return 0x7FE00000;',
            'SharedCache<ppc64>::sharedRegionWritableSize()',
            'return 0x20000000;',
            'SharedCache<ppc64>::cacheFileSuffix',
            'return "ppc64";',
            'SharedCache<ppc64>::getWritableSegmentNewAddress',
            'case CPU_TYPE_POWERPC64:',
            'SharedCache<ppc64> cache(',
            'strcmp(arch, "ppc64") == 0',
            'sysctlbyname("hw.optional.64bitops"',
        )
        for token in expected:
            self.assertIn(token, source)

        self.assertNotIn("SharedCache<ppc64>::arch()", pristine)
        self.assertNotIn('strcmp(arch, "ppc64") == 0', pristine)
        self.assertIn("#elif __ppc__ || __ppc64__", source)
        self.assertIn("#if __ppc__ || __ppc64__", source)

    def test_cache_tool_target_restoration_is_bounded_in_recorded_patch(self):
        project = (BASE / "dyld.xcodeproj/project.pbxproj").read_text()
        pristine = (PRISTINE / "dyld.xcodeproj/project.pbxproj").read_text()
        self.assertIn('VALID_ARCHS = "ppc ppc64 i386";', project)
        self.assertIn('VALID_ARCHS = "ppc ppc64 x86_64 i386";', project)
        self.assertIn('VALID_ARCHS = "ppc i386";', pristine)
        self.assertIn('VALID_ARCHS = "x86_64 i386";', pristine)

        # Preserve the historical scope of the shared-cache PR without
        # turning it into a permanent prohibition on later dyld PPC64 work.
        patch = PATCH.read_text()
        self.assertIn('VALID_ARCHS = "ppc ppc64 i386";', patch)
        self.assertIn('VALID_ARCHS = "ppc ppc64 x86_64 i386";', patch)
        self.assertNotIn("BASE_ADDRESS_ppc64", patch)
        self.assertNotIn("EXCEPTION_LIB_ppc64", patch)
        self.assertNotIn("PER_ARCH_CFLAGS_ppc64", patch)

    def test_provenance_and_patch_surface(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "24bbd98dada6742b194fbf0b9f236ce93e80ee69")
        self.assertEqual(manifest["upstream_commit"], "aa1d7f7a6fb257f393648940bfc32c06fa886458")
        self.assertEqual(manifest["donor_commit"], "038de1519d13a9bd83d8580aa41d84031a754a04")
        patch = PATCH.read_text()
        for relative in (
            "dyld.xcodeproj/project.pbxproj",
            "launch-cache/Architectures.hpp",
            "launch-cache/MachOBinder.hpp",
            "launch-cache/MachOLayout.hpp",
            "launch-cache/MachORebaser.hpp",
            "launch-cache/update_dyld_shared_cache.cpp",
        ):
            self.assertIn("src/powerpc/dyld-132.13/" + relative, patch)


    def test_ppc64_cache_slice_selection_reaches_fat_and_thin_images(self):
        layout = (BASE / "launch-cache/MachOLayout.hpp").read_text()
        pristine = (PRISTINE / "launch-cache/MachOLayout.hpp").read_text()
        # A cache root and each dependency call getSlice(); filtered fat and
        # thin files also pass through the other two switches below.
        boundaries = (
            ("const MachOLayoutAbstraction* UniversalMachOLayout::getSlice(",
             "const UniversalMachOLayout& UniversalMachOLayout::find("),
            ("bool UniversalMachOLayout::bestSliceForArch(",
             "bool UniversalMachOLayout::compatibleSubtype("),
            ("bool UniversalMachOLayout::compatibleSubtype(",
             "UniversalMachOLayout::UniversalMachOLayout("),
        )
        for start, end in boundaries:
            with self.subTest(function=start):
                active_body = layout.split(start, 1)[1].split(end, 1)[0]
                original_body = pristine.split(start, 1)[1].split(end, 1)[0]
                self.assertRegex(active_body,
                                 r"case CPU_TYPE_POWERPC:\s*case CPU_TYPE_POWERPC64:\s*case CPU_TYPE_I386:")
                self.assertNotIn("case CPU_TYPE_POWERPC64:", original_body)


if __name__ == "__main__":
    unittest.main()
