"""Source-only guard for the Darwin ksh-16.1 intmax feature probe."""

import difflib
import hashlib
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("KSH_SOURCE_TEST_ROOT", Path(__file__).resolve().parents[1]))
RELEASE = ROOT / "src/releases/10.6.8/ksh-16.1"
ACTIVE = ROOT / "src/powerpc/ksh-16.1"
SOURCE = Path("ksh/src/lib/libast/features/common")
APPLE_PATCH = Path("patches/src__lib__libast__features__common-3.diff")
EXACT_PATCH = ROOT / "patches/ksh-16.1-ppc-intmax-feature.patch"
ORIGINAL_LINE = '\t\tprintf("#if sizeof(intmax_t) == sizeof(long)\\n"\n'
FIXED_LINE = '\t\tprintf("#if defined(__LP64__)\\n");\n'


def git_blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


class KshIntmaxSourceTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        expected = []
        for relative, old, new, sha in (
            (SOURCE, ORIGINAL_LINE, FIXED_LINE, "b169f02453b640d5f1804c2f7656de0f44bc4d84"),
            (APPLE_PATCH, "+" + ORIGINAL_LINE, "+" + FIXED_LINE, "e830ba24383ba9e49819c8cb6bffa246dee58d46"),
        ):
            pristine = (RELEASE / relative).read_bytes()
            self.assertEqual(git_blob_sha(pristine), sha)
            before = pristine.decode("utf-8")
            self.assertEqual(before.count(old), 1)
            after = before.replace(old, new)
            self.assertEqual((ACTIVE / relative).read_text(), after)
            path = "src/powerpc/ksh-16.1/" + str(relative)
            expected.extend(difflib.unified_diff(
                before.splitlines(keepends=True), after.splitlines(keepends=True),
                fromfile="a/" + path, tofile="b/" + path,
            ))
        self.assertEqual(EXACT_PATCH.read_text(), "".join(expected))

    def test_archive_patch_emits_valid_per_slice_darwin_guard(self):
        makefile = (RELEASE / "Makefile").read_text()
        source = (ACTIVE / SOURCE).read_text()
        apple_patch = (ACTIVE / APPLE_PATCH).read_text()
        self.assertIn("src__lib__libast__features__common-3.diff", makefile)
        self.assertIn('+\t\tprintf("#if defined(__LP64__)\\n");\n', apple_patch)
        self.assertIn(FIXED_LINE, source)
        self.assertIn('\t\tprintf("#define _ast_intmax_long\t\t1\\n");\n', source)
        self.assertIn('\t\tprintf("#endif\\n");\n', source)
        self.assertNotIn("#if sizeof(intmax_t)", source)
        self.assertNotIn("#if sizeof(intmax_t)", apple_patch)
        self.assertEqual(source.count(FIXED_LINE), 1)
        self.assertEqual(apple_patch.count("+" + FIXED_LINE), 1)


if __name__ == "__main__":
    unittest.main()
