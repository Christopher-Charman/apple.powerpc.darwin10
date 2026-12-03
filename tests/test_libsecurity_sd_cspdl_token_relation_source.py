"""Source-only regression for the Snow Leopard tokend relation pass-through."""

import difflib
import hashlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELATIVE = Path("libsecurity_sd_cspdl-35752/lib/SDDLSession.cpp")
SOURCE = ROOT / "src/powerpc" / RELATIVE
SNAPSHOT = ROOT / "src/releases/10.6.8" / RELATIVE
CLIENT = ROOT / "src/powerpc/libsecurity_cdsa_client-36213/lib/dlclient.cpp"
PATCH = ROOT / "patches/libsecurity_sd_cspdl-35752-token-relation-break.patch"
OLD = (b"\t\t\t*reinterpret_cast<CSSM_BOOL *>(outOutputParams) = true;\n"
       b"\t\t}\n        default:")
NEW = (b"\t\t\t*reinterpret_cast<CSSM_BOOL *>(outOutputParams) = true;\n"
       b"\t\t\tbreak;\n\t\t}\n        default:")


class TokenRelationSourceTests(unittest.TestCase):
    def test_exact_apple_snapshot_and_one_line_working_delta(self):
        original = SNAPSHOT.read_bytes()
        git_blob = b"blob " + str(len(original)).encode() + b"\0" + original
        self.assertEqual(hashlib.sha1(git_blob).hexdigest(),
                         "3248a244ba0690fd4eddf995cd4e8e903e11b7f5")
        self.assertEqual(original.count(OLD), 1)
        corrected = original.replace(OLD, NEW)
        self.assertEqual(SOURCE.read_bytes(), corrected)
        path = "src/powerpc/" + RELATIVE.as_posix()
        expected_patch = "".join(difflib.unified_diff(
            original.decode().splitlines(keepends=True),
            corrected.decode().splitlines(keepends=True),
            fromfile="a/" + path, tofile="b/" + path))
        self.assertEqual(PATCH.read_text(), expected_patch)

    def test_token_relation_returns_success_before_default_error(self):
        provider = SOURCE.read_text().split(
            "case CSSM_APPLECSPDL_DB_RELATION_EXISTS:", 1)[1].split(
            "default:", 1)[0]
        self.assertIn("if (!outOutputParams)", provider)
        self.assertIn("CSSM_ERRCODE_INVALID_OUTPUT_POINTER", provider)
        self.assertIn("*reinterpret_cast<CSSM_BOOL *>(outOutputParams) = true;\n\t\t\tbreak;", provider)
        self.assertIn("CSSM_APPLECSPDL_DB_RELATION_EXISTS, &RecordType, (void**) &boolResult",
                      CLIENT.read_text())


if __name__ == "__main__":
    unittest.main()
