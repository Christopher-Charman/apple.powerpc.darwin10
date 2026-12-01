"""Source-only regression for Snow Leopard PPC Bonjour user-site titles."""
import difflib
import hashlib
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_BONJOUR_TEST_ROOT", Path(__file__).resolve().parents[1]))
RELEASE = Path("src/releases/10.6.8/apache_mod_bonjour-12/mod_bonjour2.c")
WORK = Path("src/powerpc/apache_mod_bonjour-12/mod_bonjour2.c")
PATCH = Path("patches/apache_mod_bonjour-12-ppc-title-fallback.patch")


class BonjourTitleTests(unittest.TestCase):
    def test_pristine_snapshot_and_exact_working_diff(self):
        release = (ROOT / RELEASE).read_bytes()
        working = (ROOT / WORK).read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(release)).encode() + b"\0" + release).hexdigest()
        self.assertEqual(blob, "f627855daf427472f9da112f47244f0d48cd97ad")
        self.assertEqual(release.count(b"outTitle = NULL;"), 4)
        expected = "".join(difflib.unified_diff(
            release.decode().splitlines(keepends=True),
            working.decode().splitlines(keepends=True),
            fromfile="a/" + str(WORK), tofile="b/" + str(WORK)))
        self.assertEqual((ROOT / PATCH).read_text(), expected)

    def test_title_output_contract_for_missing_and_long_titles(self):
        source = (ROOT / WORK).read_text()
        start = source.index("static void getTitle( char* inSiteFolder, char* outTitle, cmd_parms* cmd ) {")
        end = source.index("\n}\n", start)
        body = source[start:end]
        # Every early return must leave the caller's buffer as a valid empty string.
        self.assertLess(body.index("outTitle[0] = '\\0';"), body.index("if (!dir_mod)"))
        self.assertNotRegex(body, r"\boutTitle\s*=\s*NULL")
        # A successful title may exceed TITLE_MAX, but the output must terminate.
        self.assertRegex(body, r"strlcpy\(\s*outTitle,\s*titleStr,\s*TITLE_MAX\s*\+\s*1\s*\)")
        caller = source[source.index("static void registerUser(", end):]
        self.assertGreaterEqual(caller.count("getTitle( site_path, (char*)&title, cmd );"), 3)
        self.assertIn("if (*title && strcmp( title, \"\"", caller)


if __name__ == "__main__":
    unittest.main()
