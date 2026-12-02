"""Source-only checks for APR's bundled Expat byte-order selection."""

import difflib
import hashlib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path("apr-24/apr-util/apr-util/xml/expat")
SNAPSHOT = ROOT / "src/releases/10.6.8" / BASE
WORKING = ROOT / "src/powerpc" / BASE
PATCH = ROOT / "patches/apr-24-bundled-expat-ppc-endian.patch"
BLOBS = {
    "acconfig.h": "1283ad61b7daa595b4a8a814ee422d2ea75ce1a7",
    "config.h.in": "23d2c43408abbc8721f5d7d797500a6605bdc630",
}
BYTE_ORDER = re.compile(
    r"(?m)^#if (.+)\n#define XML_BYTE_ORDER (\d+)\n"
    r"#elif (.+)\n#define XML_BYTE_ORDER (\d+)\n"
    r"#else\n#define XML_BYTE_ORDER (\d+)\n#endif$"
)


def selected_order(source, macros):
    match = BYTE_ORDER.search(source)
    if not match:
        raise AssertionError("missing or ambiguous XML_BYTE_ORDER dispatch")
    big, big_value, unknown, unknown_value, default_value = match.groups()

    def matches(expression):
        terms = [term.strip() for term in expression.split("||")]
        assert all(re.fullmatch(r"defined\([A-Za-z_][A-Za-z_0-9]*\)", term)
                   for term in terms)
        return any(term[8:-1] in macros for term in terms)

    if matches(big):
        return int(big_value)
    if matches(unknown):
        return int(unknown_value)
    return int(default_value)


class APRBundledExpatEndianTests(unittest.TestCase):
    def test_pristine_snapshots_and_exact_patch(self):
        changes = []
        for name, sha in BLOBS.items():
            original = (SNAPSHOT / name).read_bytes()
            blob = b"blob " + str(len(original)).encode() + b"\0" + original
            self.assertEqual(hashlib.sha1(blob).hexdigest(), sha)
            path = f"src/powerpc/{BASE}/{name}"
            changes.extend(difflib.unified_diff(
                original.decode().splitlines(keepends=True),
                (WORKING / name).read_text().splitlines(keepends=True),
                fromfile="a/" + path, tofile="b/" + path))
        self.assertEqual(PATCH.read_text(), "".join(changes))
        self.assertEqual(PATCH.read_text().count("--- a/"), 2)

    def test_generated_macro_order_and_regeneration_template(self):
        config = (WORKING / "config.h.in").read_text()
        acconfig = (WORKING / "acconfig.h").read_text()
        block = BYTE_ORDER.search(config).group(0)
        self.assertIn(block, acconfig)
        self.assertLess(acconfig.index("@BOTTOM@"), acconfig.index(block))
        self.assertLess(config.index("#undef AP_UNKNOWN_BYTE_ORDER"),
                        config.index(block))
        self.assertLess(config.index("# if defined __BIG_ENDIAN__"),
                        config.index(block))
        self.assertLess(config.index("#undef size_t"), config.index(block))

    def test_ppc_and_unknown_endian_paths(self):
        for name in BLOBS:
            source = (WORKING / name).read_text()
            self.assertEqual(selected_order(source, {"WORDS_BIGENDIAN"}), 21)
            self.assertEqual(selected_order(source, {"__BIG_ENDIAN__"}), 21)
            self.assertEqual(selected_order(source, {"AP_UNKNOWN_BYTE_ORDER"}), 0)
            self.assertEqual(selected_order(source, set()), 12)
        scanner = (WORKING / "lib/xmltok.c").read_text()
        runtime = (WORKING / "lib/xmltok_ns.c").read_text()
        self.assertIn("#if XML_BYTE_ORDER == 21", scanner)
        self.assertIn("#if XML_BYTE_ORDER != 12", scanner)
        self.assertIn("#elif XML_BYTE_ORDER == 21", runtime)
        self.assertIn("return *(const char *)&n", runtime)
        configure = (WORKING / "configure.in").read_text()
        self.assertIn("AC_DEFINE(AP_UNKNOWN_BYTE_ORDER,1,", configure)


if __name__ == "__main__":
    unittest.main()
