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
FORMAT_PATCH = Path("patches/apache_mod_bonjour-12-ppc-name-format-bounds.patch")
TXT_PATCH = Path("patches/apache_mod_bonjour-12-ppc-txt-path-bounds.patch")


def reverse_unified_diff(source, patch):
    """Undo an exact source patch using its new-file hunk positions."""
    hunks = []
    for line in patch.splitlines(keepends=True)[2:]:
        if line.startswith("@@ "):
            match = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", line)
            if match is None:
                raise AssertionError("malformed patch hunk")
            hunks.append((int(match.group(1)), [], []))
        elif line.startswith(" "):
            hunks[-1][1].append(line[1:])
            hunks[-1][2].append(line[1:])
        elif line.startswith("-"):
            hunks[-1][1].append(line[1:])
        elif line.startswith("+"):
            hunks[-1][2].append(line[1:])
        else:
            raise AssertionError("unexpected patch line")
    lines = source.splitlines(keepends=True)
    for start, old, new in reversed(hunks):
        index = start - 1
        if lines[index:index + len(new)] != new:
            raise AssertionError("patch does not match working source")
        lines[index:index + len(new)] = old
    return "".join(lines)


class BonjourTitleTests(unittest.TestCase):
    @staticmethod
    def title_only_source(release, working):
        marker = "static void getTitle( char* inSiteFolder, char* outTitle, cmd_parms* cmd ) {"
        release_start = release.index(marker)
        release_end = release.index("\n}\n", release_start) + 3
        working_start = working.index(marker)
        working_end = working.index("\n}\n", working_start) + 3
        return release[:release_start] + working[working_start:working_end] + release[release_end:]

    def test_pristine_snapshot_and_exact_working_diff(self):
        release = (ROOT / RELEASE).read_bytes()
        working = (ROOT / WORK).read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(release)).encode() + b"\0" + release).hexdigest()
        self.assertEqual(blob, "f627855daf427472f9da112f47244f0d48cd97ad")
        self.assertEqual(release.count(b"outTitle = NULL;"), 4)
        title_only = self.title_only_source(release.decode(), working.decode())
        expected = "".join(difflib.unified_diff(
            release.decode().splitlines(keepends=True),
            title_only.splitlines(keepends=True),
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


    def test_name_format_patch_and_bounded_expansion(self):
        release = (ROOT / RELEASE).read_text()
        working = (ROOT / WORK).read_text()
        previous = reverse_unified_diff(working, (ROOT / TXT_PATCH).read_text())
        title_only = self.title_only_source(release, previous)
        expected = "".join(difflib.unified_diff(
            title_only.splitlines(keepends=True),
            previous.splitlines(keepends=True),
            fromfile="a/" + str(WORK), tofile="b/" + str(WORK)))
        self.assertEqual((ROOT / FORMAT_PATCH).read_text(), expected)

        start = working.index("static void registerUser( const char* inUserName", working.index("static void getTitle( char* inSiteFolder, char* outTitle, cmd_parms* cmd ) {"))
        end = working.index("\n}\n", start)
        body = working[start:end]
        self.assertNotIn("strncat( regName", body)
        self.assertNotIn("strncpy( regName", body)
        for value in ("title", "pw->pw_gecos", "pw->pw_name", "uidStr", "hostStr"):
            self.assertIn(f"strlcat( regName, {value}, sizeof(regName) );", body)
        self.assertEqual(body.count("j = strlen( regName );"), 5)
        self.assertEqual(body.count("j < sizeof(regName) - 1"), 2)
        self.assertIn("if (hostRef) {", body)
        self.assertIn("if (CFStringGetCString( hostRef, hostStr, sizeof(hostStr), kCFStringEncodingMacRoman ))", body)
        self.assertIn("CFRelease( hostRef );", body)


    def test_txt_path_byte_limit_and_exact_patch(self):
        working = (ROOT / WORK).read_text()
        patch = (ROOT / TXT_PATCH).read_text()
        previous = reverse_unified_diff(working, patch)
        blob = hashlib.sha1(b"blob " + str(len(previous.encode())).encode() + b"\0" + previous.encode()).hexdigest()
        self.assertEqual(blob, "88459693ca7193df7b632d6e4e67d7e035edee97")
        expected = "".join(difflib.unified_diff(
            previous.splitlines(keepends=True), working.splitlines(keepends=True),
            fromfile="a/" + str(WORK), tofile="b/" + str(WORK)))
        self.assertEqual(patch, expected)

        # Apple's TXTRecordSetValue encodes one length byte and "path=" in
        # the 255-byte entry, leaving 249 bytes for the path value.
        self.assertEqual(255 - len("path=") - 1, 249)
        self.assertIn('#define TXT_PATH_MAX (UINT8_MAX - sizeof("path="))', working)
        registration = working[working.index("static void registerService( const char* inName", working.index("static apr_status_t unregisterRefs( void* arg ) {")):]
        registration = registration[:registration.index("\n}\n")]
        self.assertLess(registration.index("if (txtLen > TXT_PATH_MAX)"), registration.index("malloc( sizeof(registrationRec) )"))
        self.assertLess(registration.index("if (txtLen > TXT_PATH_MAX)"), registration.index("(uint8_t)txtLen"))
        self.assertIn('if (txtErr != kDNSServiceErr_NoError)', registration)
        self.assertLess(registration.index('if (txtErr != kDNSServiceErr_NoError)'), registration.index('DNSServiceRegister('))
        self.assertIn('TXTRecordDeallocate(&txtRecord);\n        free(registrationRecPtr);\n        return;', registration)
        self.assertIn('if (strlen( inPath ) > TXT_PATH_MAX)', working)
        self.assertNotIn('if (strlen( inPath ) > TXT_MAX - 6)', working)


if __name__ == "__main__":
    unittest.main()
