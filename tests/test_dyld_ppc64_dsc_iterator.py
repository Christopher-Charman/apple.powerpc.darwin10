"""Source-only guard for dyld-132.13 PPC64 dsc cache iteration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("dyld-132.13/launch-cache/dsc_iterator.cpp")
PRISTINE = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
ARCHS = ROOT / "src/powerpc/dyld-132.13/launch-cache/Architectures.hpp"
PATCH = ROOT / "patches/dyld-132.13-dsc-ppc64-cache-iterator.patch"
MANIFEST = ROOT / "patches/dyld-132.13-dsc-ppc64-cache-iterator.json"

OLD = '''\telse if ( strcmp((char*)cache, "dyld_v1     ppc") == 0 ) 
\t\t\treturn dyld::walkImages<ppc>(cache, callback);
\telse'''
NEW = '''\telse if ( strcmp((char*)cache, "dyld_v1     ppc") == 0 ) 
\t\t\treturn dyld::walkImages<ppc>(cache, callback);
\telse if ( strcmp((char*)cache, "dyld_v1   ppc64") == 0 )
\t\t\treturn dyld::walkImages<ppc64>(cache, callback);
\telse'''


class DyldPPC64DscIteratorTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        pristine = PRISTINE.read_text()
        working = WORKING.read_text()
        self.assertEqual(pristine.count(OLD), 1)
        self.assertEqual(working, pristine.replace(OLD, NEW, 1))

        expected = "".join(difflib.unified_diff(
            pristine.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected)

    def test_ppc64_magic_dispatches_through_big_endian_64bit_arch(self):
        source = WORKING.read_text()
        archs = ARCHS.read_text()
        self.assertIn('"dyld_v1   ppc64"', source)
        self.assertIn("return dyld::walkImages<ppc64>(cache, callback);", source)
        self.assertIn("struct ppc64", archs)
        ppc64 = archs.split("struct ppc64", 1)[1].split("};", 1)[0]
        self.assertIn("Pointer64<BigEndian>", ppc64)

    def test_existing_cache_dispatches_are_preserved(self):
        source = WORKING.read_text()
        for magic, arch in (
            ("dyld_v1    i386", "x86"),
            ("dyld_v1  x86_64", "x86_64"),
            ("dyld_v1     ppc", "ppc"),
        ):
            self.assertIn('"' + magic + '"', source)
            self.assertIn("walkImages<" + arch + ">", source)

    def test_provenance_is_pinned(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(
            manifest["source_tree_sha"],
            "24bbd98dada6742b194fbf0b9f236ce93e80ee69",
        )
        self.assertEqual(
            manifest["upstream_commit"],
            "aa1d7f7a6fb257f393648940bfc32c06fa886458",
        )
        self.assertEqual(
            manifest["powerpc_base_commit"],
            "9fd69ba6c98bbd58e39e641347840188694eaa05",
        )


if __name__ == "__main__":
    unittest.main()
