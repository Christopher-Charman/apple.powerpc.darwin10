"""Static regression for racoon admin logout-user payload sizing on PPC32."""

import difflib
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/ipsec-93.15/ipsec-tools/racoon"
RELEASE = ROOT / "src/releases/10.6.8/ipsec-93.15/ipsec-tools/racoon"
PATCH = ROOT / "patches/ipsec-93.15-ppc32-admin-payload.patch"
ADMIN_REL = "ipsec-tools/racoon/admin.c"
RELEASE_TREE = "edb006545d3867b27fbb4c3f02db7883343d992b"
RELEASE_ADMIN_BLOB = "d8e16b984967bca6e438c1788ce5ae54a2f48fcc"


def git_output(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()


class IPsecAdminPayloadPPC32Tests(unittest.TestCase):
    def test_pristine_release_identity_and_exact_one_line_delta(self):
        self.assertEqual(
            git_output("rev-parse", "HEAD:src/releases/10.6.8/ipsec-93.15"),
            RELEASE_TREE,
        )
        self.assertEqual(
            git_output(
                "rev-parse",
                "HEAD:src/releases/10.6.8/ipsec-93.15/" + ADMIN_REL,
            ),
            RELEASE_ADMIN_BLOB,
        )
        release = (RELEASE / "admin.c").read_text(encoding="latin-1")
        active = (ACTIVE / "admin.c").read_text(encoding="latin-1")
        old = "\t\tint found = 0, len = com->ac_len - sizeof(com);"
        new = "\t\tint found = 0, len = com->ac_len - sizeof(*com);"
        self.assertEqual(release.count(old), 1)
        self.assertNotIn(new, release)
        expected = release.replace(old, new, 1)
        self.assertEqual(active, expected)

        expected_patch = "".join(difflib.unified_diff(
            release.splitlines(keepends=True),
            active.splitlines(keepends=True),
            fromfile="a/src/powerpc/ipsec-93.15/ipsec-tools/racoon/admin.c",
            tofile="b/src/powerpc/ipsec-93.15/ipsec-tools/racoon/admin.c",
        ))
        self.assertEqual(PATCH.read_text(encoding="utf-8"), expected_patch)

    def test_admin_wire_header_is_four_16_bit_fields(self):
        header = (ACTIVE / "admin.h").read_text(encoding="latin-1")
        match = re.search(
            r"struct admin_com\s*\{(?P<body>.*?)\};", header, re.S
        )
        self.assertIsNotNone(match)
        body = match.group("body")
        fields = re.findall(
            r"\b(u_int16_t|int16_t)\s+(ac_len|ac_cmd|ac_errno|ac_proto)\s*;",
            body,
        )
        self.assertEqual(
            fields,
            [
                ("u_int16_t", "ac_len"),
                ("u_int16_t", "ac_cmd"),
                ("int16_t", "ac_errno"),
                ("u_int16_t", "ac_proto"),
            ],
        )
        self.assertEqual(len(fields) * 2, 8)

    def test_official_client_builds_header_plus_full_login_payload(self):
        client = (ACTIVE / "racoonctl.c").read_text(encoding="latin-1")
        cfg = (ACTIVE / "isakmp_cfg.h").read_text(encoding="latin-1")
        login_match = re.search(r"#define\s+LOGINLEN\s+(\d+)", cfg)
        self.assertIsNotNone(login_match)
        login_len = int(login_match.group(1))
        self.assertEqual(login_len, 31)

        start = client.index("f_logoutusr(ac, av)")
        end = client.index("#endif /* ENABLE_HYBRID */", start)
        logout = client[start:end]
        self.assertIn(
            "buf = vmalloc(sizeof(*head) + LOGINLEN);", logout
        )
        self.assertIn("head->ac_len = buf->l;", logout)
        self.assertIn(
            "strlcpy((char *)(head + 1), user, LOGINLEN);", logout
        )

    def test_pointer_width_bug_rejects_official_ppc32_frame(self):
        header_size = 8
        login_len = 31
        frame_len = header_size + login_len
        ppc32_pointer_size = 4
        lp64_pointer_size = 8

        buggy_ppc32_len = frame_len - ppc32_pointer_size
        accidental_lp64_len = frame_len - lp64_pointer_size
        fixed_len = frame_len - header_size

        self.assertEqual(frame_len, 39)
        self.assertEqual(buggy_ppc32_len, 35)
        self.assertGreater(buggy_ppc32_len, login_len)
        self.assertEqual(accidental_lp64_len, login_len)
        self.assertEqual(fixed_len, login_len)

    def test_logout_handler_uses_struct_size_not_pointer_size(self):
        active = (ACTIVE / "admin.c").read_text(encoding="latin-1")
        start = active.index("case ADMIN_LOGOUT_USER:")
        end = active.index("#endif", start)
        block = active[start:end]
        self.assertIn(
            "len = com->ac_len - sizeof(*com);", block
        )
        self.assertNotIn(
            "len = com->ac_len - sizeof(com);", block
        )
        self.assertIn("if (len > LOGINLEN)", block)
        self.assertIn("memcpy(user, (char *)(com + 1), len);", block)


if __name__ == "__main__":
    unittest.main()
