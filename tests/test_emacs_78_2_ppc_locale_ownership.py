"""Source-only regression for the Darwin Emacs locale conversion."""

import difflib
import hashlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REL = Path("emacs-78.2/emacs/src/mac.c")
SOURCE = ROOT / "src/powerpc" / REL
SNAPSHOT = ROOT / "src/releases/10.6.8" / REL
PATCH = ROOT / "patches/emacs-78.2-ppc-locale-ownership.patch"


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


class EmacsLocaleOwnershipTests(unittest.TestCase):
    def test_pristine_release_blob_and_exact_working_patch(self):
        original = SNAPSHOT.read_bytes()
        corrected = SOURCE.read_bytes()
        self.assertEqual(blob_sha(original), "f48b879b316c6c2a1e4a5c5044997cec847a81fc")
        self.assertEqual(blob_sha(corrected), "225ae9d023608f65fcf10cc383f289a6d976696a")
        expected = "".join(difflib.unified_diff(
            original.decode().splitlines(keepends=True),
            corrected.decode().splitlines(keepends=True),
            fromfile="a/src/powerpc/emacs-78.2/emacs/src/mac.c",
            tofile="b/src/powerpc/emacs-78.2/emacs/src/mac.c"))
        self.assertEqual(PATCH.read_text(), expected)

    def test_locale_uses_data_length_and_keeps_get_value_borrowed(self):
        original = SNAPSHOT.read_text().split("mac_get_system_locale ()", 1)[1].split("#ifdef MAC_OSX", 1)[0]
        source = SOURCE.read_text().split("mac_get_system_locale ()", 1)[1].split("#ifdef MAC_OSX", 1)[0]
        self.assertIn("CFLocaleGetValue(locale, kCFLocaleIdentifier)", source)
        self.assertIn("make_string ((const char *) sdata, CFDataGetLength (data))", source)
        self.assertNotIn("build_string(sdata)", source)
        self.assertNotIn("CFRelease(string)", source)
        self.assertIn("CFRelease(data)", source)
        self.assertIn("CFRelease(locale)", source)
        self.assertIn("build_string(sdata)", original)
        self.assertIn("CFRelease(string)", original)


if __name__ == "__main__":
    unittest.main()
