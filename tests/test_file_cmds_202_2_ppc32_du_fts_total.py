"""Source-only guard for file_cmds-202.2 du totals on PPC32."""

import difflib
import hashlib
import json
import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = "file_cmds-202.2"
ACTIVE = ROOT / "src/powerpc" / COMPONENT
PRISTINE = ROOT / "src/releases/10.6.8" / COMPONENT
RELATIVE = Path("du/du.c")
PATCH = ROOT / "patches/file_cmds-202.2-ppc32-du-fts-total.patch"
MANIFEST = ROOT / "patches/file_cmds-202.2-ppc32-du-fts-total.json"
BASE_TREE = "e4821cc0b5fdf7ba06335e41e4bb9eff282679a5"
BASE_BLOB = "966a986ce0f4b10c8548f51d428e1181c50e1357"
SOURCE_PATH = "src/powerpc/file_cmds-202.2/du/du.c"


def git_blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def component_files(directory):
    return {p.relative_to(directory): p.read_bytes()
            for p in directory.rglob("*") if p.is_file()}


class DuPpc32FtsTotalTests(unittest.TestCase):
    def test_pristine_identity_and_bounded_delta(self):
        pristine = component_files(PRISTINE)
        active = component_files(ACTIVE)
        self.assertEqual(set(active), set(pristine))
        self.assertEqual(git_blob_sha(pristine[RELATIVE]), BASE_BLOB)
        self.assertEqual({p for p in active if active[p] != pristine[p]}, {RELATIVE})
        old = pristine[RELATIVE].decode("latin-1")
        new = active[RELATIVE].decode("latin-1")
        self.assertIn("(off_t *)&p->fts_number", old)
        self.assertIn("(off_t *)&p->fts_parent->fts_number", old)
        self.assertNotIn("(off_t *)&", new)

    def test_exact_patch_and_release_lineage(self):
        before = (PRISTINE / RELATIVE).read_text(encoding="latin-1")
        after = (ACTIVE / RELATIVE).read_text(encoding="latin-1")
        expected = "".join(difflib.unified_diff(
            before.splitlines(keepends=True), after.splitlines(keepends=True),
            fromfile="a/" + SOURCE_PATH, tofile="b/" + SOURCE_PATH))
        self.assertEqual(PATCH.read_text(encoding="utf-8"), expected)
        metadata = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(metadata["release_tree_sha"], BASE_TREE)
        self.assertEqual(metadata["base_file_shas"][str(RELATIVE)], BASE_BLOB)
        self.assertEqual(metadata["patch"], str(PATCH.relative_to(ROOT)))
        for version, tag in (("10.5.8", "file_cmds-188"),
                             ("10.6.8", "file_cmds-202.2")):
            record = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
            self.assertIn(("file_cmds", tag),
                          {(item["project"], item["tag"]) for item in record["projects"]})

    def test_ppc32_abi_counterexample(self):
        fts = (ROOT / "src/powerpc/Libc-594.9.5/include/fts.h").read_text(encoding="latin-1")
        types = (ROOT / "src/powerpc/xnu-1504.15.3/bsd/sys/_types.h").read_text(encoding="latin-1")
        self.assertRegex(fts, r"long\s+fts_number;[^\n]*\n\s*void\s*\*fts_pointer;")
        self.assertRegex(types, r"typedef\s+__int64_t\s+__darwin_off_t;")
        # PPC32 is big endian: one 64-bit off_t store spans a 32-bit long and pointer.
        number, pointer = struct.unpack(">II", struct.pack(">Q", 1))
        self.assertEqual((number, pointer), (0, 1))

    def test_directory_and_root_accounting_paths(self):
        source = (ACTIVE / RELATIVE).read_text(encoding="latin-1")
        self.assertIn("du_total(FTSENT *p)", source)
        self.assertIn("calloc(1, sizeof(off_t))", source)
        self.assertEqual(source.count("if (p->fts_level == FTS_ROOTLEVEL)"), 2)
        self.assertEqual(source.count("*du_total(p->fts_parent) +="), 2)
        self.assertIn("savednumber += *ftsnum;", source)
        self.assertIn("savednumber += blocks;", source)
        self.assertIn("free(p->fts_pointer);\n\t\t\t\tp->fts_pointer = NULL;", source)
        self.assertIn("howmany(savednumber, blocksize)", source)
        self.assertIn("p->fts_statp->st_size < TWO_TB", source)
        self.assertEqual(source.count("fts_number"), 1)  # explanatory comment only


if __name__ == "__main__":
    unittest.main()
