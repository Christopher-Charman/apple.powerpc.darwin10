"""Source-only regression for Darwin efax modem event-loop re-arming."""

import difflib
import hashlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELATIVE = Path("efax-35/efax/efaxos.c")
SOURCE = ROOT / "src/powerpc" / RELATIVE
SNAPSHOT = ROOT / "src/releases/10.6.8" / RELATIVE
PATCH = ROOT / "patches/efax-35-ppc-select-rearm.patch"


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


class EfaxSelectRearmTests(unittest.TestCase):
    def test_pristine_source_and_exact_patch(self):
        original = SNAPSHOT.read_bytes()
        corrected = SOURCE.read_bytes()
        self.assertEqual(blob_sha(original), "ef836ca421f36f8cd381f18456af19c5e01ccc17")
        self.assertEqual(blob_sha(corrected), "029707b31f46322e13e63d0ffe3ae555c7005d2a")
        expected = "".join(difflib.unified_diff(
            original.decode().splitlines(keepends=True),
            corrected.decode().splitlines(keepends=True),
            fromfile="a/src/powerpc/efax-35/efax/efaxos.c",
            tofile="b/src/powerpc/efax-35/efax/efaxos.c"))
        self.assertEqual(PATCH.read_text(), expected)

    def test_every_select_retry_arms_all_darwin_inputs(self):
        source = SOURCE.read_text().split("int tdata ( TFILE *f, int t )", 1)[1]
        loop = source.split("for (;;)", 1)[1].split("n = select", 1)[0]
        self.assertIn("FD_ZERO (&fds)", loop)
        self.assertIn("FD_SET(f->fd, &fds)", loop)
        self.assertIn("FD_SET(sysEventPipes[0], &fds)", loop)
        self.assertIn("FD_SET(clientEventFd, &fds)", loop)
        self.assertIn("timeout.tv_sec  = t / 10", loop)
        self.assertIn("timeout.tv_usec = ( t % 10 ) * 100000", loop)
        self.assertIn("maxfd = f->fd", loop)
        original = SNAPSHOT.read_text().split("int tdata ( TFILE *f, int t )", 1)[1]
        self.assertLess(original.index("FD_ZERO (&fds)"), original.index("for (;;)") )
        self.assertGreater(source.index("FD_ZERO (&fds)"), source.index("for (;;)") )
        self.assertIn("err = sysEventMonitorUpdate(f)", source)
        self.assertIn("err = clientEventUpdate()", source)


if __name__ == "__main__":
    unittest.main()
