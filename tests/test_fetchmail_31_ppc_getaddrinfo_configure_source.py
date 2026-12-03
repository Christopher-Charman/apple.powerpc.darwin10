"""Source-only regression for Apple's fetchmail getaddrinfo signal mask policy."""

import difflib
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "src/powerpc/fetchmail-31"
SNAPSHOT = ROOT / "src/releases/10.6.8/fetchmail-31"
PATCH = ROOT / "patches/fetchmail-31-ppc-getaddrinfo-configure-source.patch"
METADATA = ROOT / "patches/fetchmail-31-ppc-getaddrinfo-configure-source.json"
FILES = (
    Path("fetchmail/configure.ac"),
    Path("patches/getaddrinfo_signal_unsafe.diff"),
)
DARWIN_CASE = b"\tdarwin9*)\t\t\t\tgai_ts=yes ;;\n"


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def exact_diff(before, after, relative):
    path = "src/powerpc/fetchmail-31/" + str(relative)
    return "".join(difflib.unified_diff(
        before.decode("latin1").splitlines(keepends=True),
        after.decode("latin1").splitlines(keepends=True),
        fromfile="a/" + path,
        tofile="b/" + path,
    )).encode("latin1")


class FetchmailGetaddrinfoSourceTests(unittest.TestCase):
    def test_pristine_blobs_and_exact_working_patch(self):
        metadata = json.loads(METADATA.read_text())
        self.assertEqual(metadata["source_tree_sha"], "25b666bd389c39d59eddf007b7322f56571b60d6")
        self.assertEqual(metadata["apple_commit"], "21dacceef6e2f0fbd791ff47806f8a5c8ab99195")
        expected = b""
        for relative in FILES:
            original = (SNAPSHOT / relative).read_bytes()
            corrected = (WORK / relative).read_bytes()
            recorded = metadata["source_blobs"][str(relative)]
            self.assertEqual(blob_sha(original), recorded["pristine"])
            self.assertEqual(blob_sha(corrected), recorded["corrected"])
            expected += exact_diff(original, corrected, relative)
        self.assertEqual(PATCH.read_bytes(), expected)

    def test_generated_and_regenerable_configure_keep_darwin_mask(self):
        original = (SNAPSHOT / FILES[0]).read_bytes()
        corrected = (WORK / FILES[0]).read_bytes()
        self.assertEqual(original.count(DARWIN_CASE), 1)
        self.assertEqual(corrected, original.replace(DARWIN_CASE, b""))

        generated = (WORK / "fetchmail/configure").read_bytes()
        self.assertEqual(generated, (SNAPSHOT / "fetchmail/configure").read_bytes())
        section = generated.split(b"checking if your getaddrinfo is async-signal-safe", 1)[1]
        section = section.split(b"# This version of the Kerberos", 1)[0]
        self.assertNotIn(b"darwin9*", section)
        self.assertNotIn(b"darwin10*", section)
        self.assertIn(b"linux*)", section)

        wrapper = (WORK / "fetchmail/fm_getaddrinfo.c").read_bytes()
        self.assertIn(b"#ifndef GETADDRINFO_ASYNCSAFE", wrapper)
        self.assertIn(b"sigaddset(&ss, SIGALRM)", wrapper)
        self.assertIn(b"sigprocmask(SIG_BLOCK, &ss, &os)", wrapper)

    def test_extraction_patch_carries_the_same_correction(self):
        original_ac = (SNAPSHOT / FILES[0]).read_bytes()
        corrected_ac = (WORK / FILES[0]).read_bytes()
        original_patch = (SNAPSHOT / FILES[1]).read_bytes()
        corrected_patch = (WORK / FILES[1]).read_bytes()
        added = "".join(difflib.unified_diff(
            original_ac.decode("latin1").splitlines(keepends=True),
            corrected_ac.decode("latin1").splitlines(keepends=True),
            fromfile="fetchmail-6.3.11.orig/configure.ac",
            tofile="fetchmail-6.3.11/configure.ac",
        )).encode("latin1")
        self.assertEqual(corrected_patch, original_patch + added)
        self.assertIn(b"getaddrinfo_signal_unsafe.diff", (WORK / "Makefile").read_bytes())


if __name__ == "__main__":
    unittest.main()
