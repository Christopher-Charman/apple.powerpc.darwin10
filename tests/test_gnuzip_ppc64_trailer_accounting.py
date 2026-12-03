"""Source-only guard for gzip trailer accounting on PPC64 LP64."""

import difflib
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
REL = Path("gnuzip-30/gzip/zip.c")
SNAPSHOT = ROOT / "src/releases/10.6.8" / REL
WORKING = ROOT / "src/powerpc" / REL
PATCH = ROOT / "patches/gnuzip-30-ppc64-trailer-accounting.patch"
HEADER = ROOT / "src/powerpc/gnuzip-30/gzip/gzip.h"
OLD = "    header_bytes += 2*sizeof(long);"
NEW = "    header_bytes += 8; /* CRC32 and ISIZE are four bytes each, also on PPC64. */"


class GnuzipPPC64TrailerSourceTests(unittest.TestCase):
    def test_exact_working_tree_patch_preserves_snapshot(self):
        snapshot = SNAPSHOT.read_text()
        working = WORKING.read_text()
        self.assertEqual(snapshot.count(OLD), 1)
        self.assertEqual(working, snapshot.replace(OLD, NEW, 1))
        expected = "".join(difflib.unified_diff(
            snapshot.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(REL),
            tofile="b/src/powerpc/" + str(REL),
        ))
        self.assertEqual(PATCH.read_text(), expected)

    def test_two_four_byte_trailer_fields_are_counted_as_eight_bytes(self):
        source = WORKING.read_text()
        header = HEADER.read_text()
        self.assertIn("put_long(crc);\n    put_long((ulg)bytes_in);\n" + NEW, source)
        self.assertIn("#define put_long(n)", header)
        self.assertIn("put_short((n) & 0xffff);", header)
        self.assertIn("put_short(((ulg)(n)) >> 16);", header)
        self.assertIn("outbuf[outcnt++] = (uch) ((w) & 0xff);", header)
        self.assertIn("outbuf[outcnt++] = (uch) ((ush)(w) >> 8);", header)
        self.assertEqual(2 * (2 + 2), 8)
        self.assertNotEqual(2 * 8, 8)  # PPC64 LP64: sizeof(long) is eight.


if __name__ == "__main__":
    unittest.main()
