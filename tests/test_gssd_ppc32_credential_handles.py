"""Source-only regression for gssd's 64-bit MIG to native GSS handles."""

import difflib
import hashlib
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/powerpc/gssd-31/gssd.c"
SNAPSHOT = ROOT / "src/releases/10.6.8/gssd-31/gssd.c"
HEADER = ROOT / "src/powerpc/gssd-31/gssd_mach_types.h"
DEFS = ROOT / "src/powerpc/gssd-31/gssd_mach.defs"
PATCH = ROOT / "patches/gssd-31-ppc32-credential-handles.patch"


class GssdCredentialHandleTests(unittest.TestCase):
    def test_pinned_apple_blob_and_exact_patch(self):
        original = SNAPSHOT.read_bytes()
        blob = b"blob " + str(len(original)).encode() + b"\0" + original
        self.assertEqual(hashlib.sha1(blob).hexdigest(),
                         "c257462c1eccfa46cc16eaafd5af5f16fbccdaa6")
        source = SOURCE.read_text()
        path = "src/powerpc/gssd-31/gssd.c"
        expected = "".join(difflib.unified_diff(
            original.decode().splitlines(keepends=True),
            source.splitlines(keepends=True),
            fromfile="a/" + path, tofile="b/" + path))
        self.assertEqual(PATCH.read_text(), expected)
        self.assertIn("typedef uint64_t gss_cred;", HEADER.read_text())
        self.assertIn("type gss_cred = uint64_t;", DEFS.read_text())

    def test_native_credential_is_used_across_both_server_paths(self):
        source = SOURCE.read_text()
        acquire = source.split("static uint32_t\ndo_acquire_cred(", 1)[1].split(
            "typedef struct {\n\tgss_ctx_id_t gss_cntx;", 1)[0]
        init = source.split("kern_return_t\nsvc_mach_gss_init_sec_context(", 1)[1].split(
            "kern_return_t\nsvc_mach_gss_accept_sec_context(", 1)[0]
        accept = source.split("kern_return_t\nsvc_mach_gss_accept_sec_context(", 1)[1].split(
            "kern_return_t\nsvc_mach_gss_log_error(", 1)[0]
        self.assertIn("gss_cred_id_t *cred_handle, uint32_t flags)", acquire)
        self.assertEqual(acquire.count("cred_handle,\n"), 3)
        for body in (init, accept):
            self.assertIn("gss_cred_id_t credential = CAST(gss_cred_id_t, *cred_handle);", body)
            self.assertIn("gssd_enter(credential);", body)
            self.assertIn("gssd_remove(credential);", body)
            self.assertIn("gss_release_cred(&mstat, &credential);", body)
            self.assertIn("*cred_handle = CAST(gss_cred, credential);", body)
            self.assertLess(body.index("gss_release_cred(&mstat, &credential);"),
                            body.index("*cred_handle = CAST(gss_cred, credential);"))
            self.assertNotIn("(gss_cred_id_t *) cred_handle", body)
        self.assertIn("&credential, gssd_flags);", init)
        self.assertIn("(minor_stat, credential,", init)
        self.assertIn("&credential,\n\t\t\t\t\tNULL, NULL);", accept)
        self.assertIn("credential,\t// Acceptor's credential handle", accept)

    def test_big_endian_ppc32_wire_half_word(self):
        pointer = 0x12345678
        native = struct.pack(">I", pointer)
        old_wire = native + b"\0" * 4
        corrected_wire = struct.pack(">Q", pointer)
        self.assertEqual(struct.unpack(">Q", old_wire)[0] & 0xffffffff, 0)
        self.assertEqual(struct.unpack(">Q", corrected_wire)[0], pointer)


if __name__ == "__main__":
    unittest.main()
