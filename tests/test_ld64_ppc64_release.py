"""Source-only guard for ld64-95.2.12 PPC/PPC64 Release restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("ld64-95.2.12/ld64.xcodeproj/project.pbxproj")
PRISTINE = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/ld64-95.2.12-ppc-ppc64-release.patch"
MANIFEST = ROOT / "patches/ld64-95.2.12-ppc64-release.json"

OLD_ARCH = "\t\t\t\tARCHS = x86_64;"
NEW_ARCH = '\t\t\t\tARCHS = "ppc ppc64";'
OLD_VALID = '\t\t\t\tVALID_ARCHS = "x86_64 i386 ppc";'
NEW_VALID = '\t\t\t\tVALID_ARCHS = "x86_64 i386 ppc ppc64";'


class Ld64PPC64ReleaseTests(unittest.TestCase):
    def test_exact_pristine_release_delta(self):
        pristine = PRISTINE.read_text()
        working = WORKING.read_text()
        expected = pristine.replace(OLD_ARCH, NEW_ARCH, 1).replace(OLD_VALID, NEW_VALID, 1)
        self.assertEqual(working, expected)

        expected_patch = "".join(difflib.unified_diff(
            pristine.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "6eddbd84730dc25fb0e273d21dc60b484cb2a6a1")
        self.assertEqual(manifest["upstream_commit"], "17c3bf31a959c0abd9658ab7657e51c54c4daa84")

    def test_ppc64_linker_paths_exist(self):
        arch = (ROOT / "src/powerpc/ld64-95.2.12/src/ld/Architectures.hpp").read_text()
        opts = (ROOT / "src/powerpc/ld64-95.2.12/src/ld/Options.cpp").read_text()
        main = (ROOT / "src/powerpc/ld64-95.2.12/src/ld/ld.cpp").read_text()
        reloc = (ROOT / "src/powerpc/ld64-95.2.12/src/ld/MachOReaderRelocatable.hpp").read_text()
        dylib = (ROOT / "src/powerpc/ld64-95.2.12/src/ld/MachOReaderDylib.hpp").read_text()
        writer = (ROOT / "src/powerpc/ld64-95.2.12/src/ld/MachOWriterExecutable.hpp").read_text()

        self.assertIn("struct ppc64", arch)
        self.assertIn('strcmp(architecture, "ppc64")', opts)
        self.assertIn("CPU_TYPE_POWERPC64", opts)
        self.assertIn("Reader<ppc64>::validFile", main)
        self.assertIn("Writer<ppc64>", main)
        self.assertIn("Reader<ppc64>::validFile", reloc)
        self.assertIn("Reader<ppc64>::validFile", dylib)
        self.assertIn("MachHeaderAtom<ppc64>::setHeaderInfo", writer)
        self.assertIn('getArchString()  { return "ppc64"; }', writer)


if __name__ == "__main__":
    unittest.main()
