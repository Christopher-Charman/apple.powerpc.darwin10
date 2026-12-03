"""Source-only regression for CopyHFSMeta raw-device extent copying."""
import difflib
import hashlib
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_HFS_TEST_ROOT", Path(__file__).resolve().parents[1]))
RELEASE = Path("src/releases/10.6.8/hfs-183.1/CopyHFSMeta/DeviceWrapper.c")
WORK = Path("src/powerpc/hfs-183.1/CopyHFSMeta/DeviceWrapper.c")
PATCH = Path("patches/hfs-183.1-ppc-device-copy-io.patch")


class DeviceCopyIOTests(unittest.TestCase):
    def test_pinned_snapshot_and_exact_patch(self):
        original = (ROOT / RELEASE).read_bytes()
        working = (ROOT / WORK).read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(original)).encode() + b"\0" + original).hexdigest()
        self.assertEqual(blob, "27c9116f97e9a025504f05b5825d21f5cfb10d10")
        expected = "".join(difflib.unified_diff(
            original.decode().splitlines(keepends=True),
            working.decode().splitlines(keepends=True),
            fromfile="a/" + str(WORK), tofile="b/" + str(WORK)))
        self.assertEqual((ROOT / PATCH).read_text(), expected)
        self.assertEqual(expected.count("@@"), 2)  # One bounded hunk.

    def test_bounded_buffer_and_actual_io_progress(self):
        source = (ROOT / WORK).read_text()
        writer = source.split("writeExtent(struct IOWrapper", 1)[1].split("/*\n * Device files", 1)[0]
        self.assertIn("const size_t bufSize = 1024 * 1024;", writer)
        self.assertRegex(writer, r"size_t amt = MIN\(bufSize, len - total\)")
        self.assertRegex(writer, r"nread = pread\(devp->fd, buffer, amt, start \+ total\)")
        self.assertRegex(writer, r"if \(nread <= 0\)[\s\S]*?return -1;")
        self.assertRegex(writer, r"while \(written < \(size_t\)nread\)")
        self.assertRegex(writer, r"pwrite\(ctx->fd, buffer \+ written,\s*\(size_t\)nread - written, start \+ total \+ written\)")
        self.assertRegex(writer, r"if \(nwritten <= 0\)[\s\S]*?return -1;")
        self.assertRegex(writer, r"written \+= nwritten;[\s\S]*?bp\(nread\);\s*total \+= nread;")
        self.assertNotIn("buffer + total", writer)
        self.assertNotIn("bp(amt)", writer)
        self.assertNotIn("total += amt", writer)


if __name__ == "__main__":
    unittest.main()
