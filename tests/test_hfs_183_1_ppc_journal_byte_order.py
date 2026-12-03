"""Source-only regression for HFS journal-info byte order on PowerPC."""
import difflib
import hashlib
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_HFS_TEST_ROOT", Path(__file__).resolve().parents[1]))
REL = Path("src/releases/10.6.8/hfs-183.1/hfs_util/hfsutil_jnl.c")
WORK = Path("src/powerpc/hfs-183.1/hfs_util/hfsutil_jnl.c")
PATCH = Path("patches/hfs-183.1-ppc-journal-byte-order.patch")
BYTE_ORDER = Path("src/powerpc/xnu-1504.15.3/libkern/libkern/OSByteOrder.h")
OLD = b"#define SWAP_BE64(x) OSSwapConstInt64(x)"
NEW = b"#define SWAP_BE64(x) OSSwapBigToHostInt64(x)"


class HFSJournalByteOrderTests(unittest.TestCase):
    def test_pristine_release_and_exact_patch(self):
        original = (ROOT / REL).read_bytes()
        working = (ROOT / WORK).read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(original)).encode() + b"\0" + original).hexdigest()
        self.assertEqual(blob, "babee482709e684b442ce32b81d8ec44ca4fc2d3")
        self.assertEqual(original.count(OLD), 1)
        self.assertEqual(working, original.replace(OLD, NEW))
        expected = "".join(difflib.unified_diff(
            original.decode().splitlines(keepends=True),
            working.decode().splitlines(keepends=True),
            fromfile="a/" + str(WORK), tofile="b/" + str(WORK)))
        self.assertEqual((ROOT / PATCH).read_text(), expected)

    def test_journal_fields_use_endian_aware_conversion(self):
        source = (ROOT / WORK).read_text()
        self.assertRegex(source, r"myjib->offset\s*=\s*SWAP_BE64\(myjib->offset\)")
        self.assertRegex(source, r"myjib->size\s*=\s*SWAP_BE64\(myjib->size\)")
        header = (ROOT / BYTE_ORDER).read_text()
        big = header.split("#if\t\tdefined(__BIG_ENDIAN__)", 1)[1].split("#elif\t\tdefined(__LITTLE_ENDIAN__)", 1)[0]
        little = header.split("#elif\t\tdefined(__LITTLE_ENDIAN__)", 1)[1]
        self.assertRegex(big, r"#define OSSwapBigToHostInt64\(x\)\s+\(\(uint64_t\)\(x\)\)")
        self.assertRegex(little, r"#define OSSwapBigToHostInt64\(x\)\s+OSSwapInt64\(x\)")
        # Representative on-disk offset/size remain host values on big-endian PPC.
        for value in (0x123456789ABCDEF0, 0x0000000000800000):
            disk = value.to_bytes(8, "big")
            self.assertEqual(int.from_bytes(disk, "big"), value)
            self.assertEqual(int.from_bytes(disk, "little").to_bytes(8, "little"), disk)
            self.assertNotEqual(int.from_bytes(disk, "little"), value)


if __name__ == "__main__":
    unittest.main()
