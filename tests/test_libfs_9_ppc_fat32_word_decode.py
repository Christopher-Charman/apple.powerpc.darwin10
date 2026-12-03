"""Source-only regression for libfs FAT32 BPB decoding on big-endian PowerPC."""

import difflib
import hashlib
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_LIBFS_TEST_ROOT", Path(__file__).resolve().parents[1]))
RELEASE = Path("src/releases/10.6.8/libfs-9/bpb.h")
WORK = Path("src/powerpc/libfs-9/bpb.h")
CONSUMER = Path("src/powerpc/libfs-9/FSFormatName.c")
PATCH = Path("patches/libfs-9-ppc-fat32-word-decode.patch")
ORIGINAL_BLOB = "89d2e20d66bedb04723e9ef589513bc71e768e7e"
OLD = b"\t\t\t + (((u_int8_t *)(x))[3] << 24))"
NEW = b"\t\t\t + ((u_int32_t)((u_int8_t *)(x))[3] << 24))"


class LibfsPPCFAT32WordDecodeTests(unittest.TestCase):
    def test_pristine_release_and_exact_patch(self):
        original = (ROOT / RELEASE).read_bytes()
        working = (ROOT / WORK).read_bytes()
        blob = b"blob " + str(len(original)).encode() + b"\0" + original
        self.assertEqual(hashlib.sha1(blob).hexdigest(), ORIGINAL_BLOB)
        self.assertEqual(original.count(OLD), 1)
        self.assertEqual(working, original.replace(OLD, NEW))
        expected = "".join(difflib.unified_diff(
            original.decode().splitlines(keepends=True),
            working.decode().splitlines(keepends=True),
            fromfile="a/" + str(WORK), tofile="b/" + str(WORK)))
        self.assertEqual((ROOT / PATCH).read_text(), expected)

    def test_ppc_branch_promotes_top_byte_before_shift(self):
        source = (ROOT / WORK).read_text()
        self.assertIn("#include <machine/endian.h>", source)
        big = source.split("#else\n#define getushort", 1)[1].split("#endif", 1)[0]
        self.assertIn(NEW.decode().strip(), big)
        self.assertIsNotNone(re.search(
            r"#define getulong\(x\).*\[0\].*\\\n.*\[2\].*\\\n.*\[3\]",
            big, re.S))
        self.assertIn("#define\tgetulong(x)\t*((u_int32_t *)(x))", source)

        # Before the cast, C promotes uint8_t to signed int; 0x80 << 24
        # exceeds INT_MAX. The new uint32_t shift is defined for every byte.
        for raw in (b"\x00\x00\x00\x80", b"\xff\xff\xff\xff",
                    b"\x78\x56\x34\x12"):
            self.assertEqual(
                sum(byte << (8 * index) for index, byte in enumerate(raw)),
                int.from_bytes(raw, "little"))
        self.assertGreater(0x80 << 24, (1 << 31) - 1)

    def test_real_fat32_consumers_use_decoder(self):
        consumer = (ROOT / CONSUMER).read_text()
        self.assertIn("FATSectors = getulong(b710->bpbBigFATsecs);", consumer)
        self.assertIn("TotalSectors = getulong(b710->bpbHugeSectors);", consumer)


if __name__ == "__main__":
    unittest.main()
