"""Source-only guard for doc_cmds-47 makewhatis inode ordering."""

import difflib
import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = "doc_cmds-47"
ACTIVE = ROOT / "src/powerpc" / COMPONENT
PRISTINE = ROOT / "src/releases/10.6.8" / COMPONENT
RELATIVE = Path("makewhatis/makewhatis.c")
SOURCE_PATH = "src/powerpc/doc_cmds-47/makewhatis/makewhatis.c"
PATCH = ROOT / "patches/doc_cmds-47-ppc-inode-order.patch"
MANIFEST = ROOT / "patches/doc_cmds-47-ppc-inode-order.json"
BASE_TREE = "af2553944c6dc2a8766d533471a0b4535755b26a"
BASE_BLOB = "9a8ece4638b68a4d070052f6219b203dbece1c65"
OLD = "\treturn p1->inode - p2->inode;"
NEW = ("\t/* ino_t may be wider than the int returned by qsort comparators. */\n"
       "\treturn (p1->inode < p2->inode) ? -1 : 1;")


def git_blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def component_files(directory):
    return {p.relative_to(directory): p.read_bytes() for p in directory.rglob("*") if p.is_file()}


class DocCmdsInodeOrderTests(unittest.TestCase):
    def test_pristine_and_bounded_source_delta(self):
        pristine = component_files(PRISTINE)
        active = component_files(ACTIVE)
        self.assertEqual(set(active), set(pristine))
        self.assertEqual(git_blob_sha(pristine[RELATIVE]), BASE_BLOB)
        self.assertEqual({p for p in active if active[p] != pristine[p]}, {RELATIVE})
        self.assertEqual(pristine[RELATIVE].decode("latin-1").count(OLD), 1)
        self.assertEqual(active[RELATIVE].decode("latin-1"),
                         pristine[RELATIVE].decode("latin-1").replace(OLD, NEW))

    def test_exact_patch_and_provenance(self):
        before = (PRISTINE / RELATIVE).read_text(encoding="latin-1")
        after = (ACTIVE / RELATIVE).read_text(encoding="latin-1")
        expected = "".join(difflib.unified_diff(
            before.splitlines(keepends=True), after.splitlines(keepends=True),
            fromfile="a/" + SOURCE_PATH, tofile="b/" + SOURCE_PATH))
        self.assertEqual(PATCH.read_text(encoding="utf-8"), expected)
        metadata = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(metadata["release_tree_sha"], BASE_TREE)
        self.assertEqual(metadata["upstream_tag"], COMPONENT)
        self.assertEqual(metadata["base_file_shas"][str(RELATIVE)], BASE_BLOB)
        self.assertEqual(metadata["patch"], str(PATCH.relative_to(ROOT)))

    def test_leopard_and_snow_release_membership(self):
        for version in ("10.5.8", "10.6.8"):
            record = json.loads((ROOT / "source-releases" / (version + ".json")).read_text(encoding="utf-8"))
            members = {(item["project"], item["tag"]) for item in record["projects"]}
            self.assertIn(("doc_cmds", "doc_cmds-47"), members)
        makefile = (ACTIVE / "makewhatis/GNUmakefile").read_text(encoding="latin-1")
        self.assertIn("MACHINE=", makefile)
        self.assertIn("powerpc", makefile)

    def test_darwin_10_inode_abi_and_narrowing_counterexample(self):
        xnu = ROOT / "src/powerpc/xnu-1504.15.3/bsd/sys"
        types = (xnu / "_types.h").read_text(encoding="latin-1")
        cdefs = (xnu / "cdefs.h").read_text(encoding="latin-1")
        self.assertRegex(types, r"typedef\s+__uint64_t\s+__darwin_ino64_t;")
        self.assertRegex(types, r"typedef\s+__darwin_ino64_t\s+__darwin_ino_t;")
        self.assertRegex(cdefs, r"else /\* default \*/\s*#\s*define __DARWIN_64_BIT_INO_T 1")
        # Distinct inodes collide after the old unsigned subtraction is narrowed to int32.
        a, b = 1, (1 << 32) + 1
        narrowed = ((a - b) & ((1 << 32) - 1))
        self.assertEqual(narrowed, 0)
        self.assertLess(a, b)
        source = (ACTIVE / RELATIVE).read_text(encoding="latin-1")
        comparator = source.split("pagesort(const void *a, const void *b)", 1)[1].split("\n}", 1)[0]
        self.assertIn("if (p1->inode == p2->inode)", comparator)
        self.assertIn("return strcmp(p1->name, p2->name);", comparator)
        self.assertRegex(comparator, r"return \(p1->inode < p2->inode\) \? -1 : 1;")
        self.assertNotIn("p1->inode - p2->inode", comparator)


if __name__ == "__main__":
    unittest.main()
