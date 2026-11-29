"""Source-only guard for libgcc-13 PPC64 Leopard compatibility directives."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("libgcc-13/stub.c")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/libgcc-13-ppc64-compat-stubs.patch"
MANIFEST = ROOT / "patches/libgcc-13-ppc64-compat-stubs.json"
GCC_ROOT = ROOT / "src/releases/10.6.8/gcc-5646"
DARWIN_H = GCC_ROOT / "gcc/config/rs6000/darwin.h"
T_DARWIN = GCC_ROOT / "gcc/config/rs6000/t-darwin"
DARWIN_105_MAP = GCC_ROOT / "gcc/config/rs6000/darwin-libgcc.10.5.ver"
PPC64_MAP = GCC_ROOT / "gcc/config/rs6000/libgcc-ppc64.ver"

OLD = "#if __ppc__\nFUNCTION_IN_LIBGCC_DYLIB_IN_10_4_THROUGH_10_5(__divtc3)"
NEW = "#if __ppc__ || __ppc64__\nFUNCTION_IN_LIBGCC_DYLIB_IN_10_4_THROUGH_10_5(__divtc3)"


class LibgccPPC64CompatibilityTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        pristine = UPSTREAM.read_bytes()
        working = WORKING.read_bytes()
        blob = b"blob " + str(len(pristine)).encode() + b"\0" + pristine
        self.assertEqual(
            hashlib.sha1(blob).hexdigest(),
            "4ab0c194bc31e90590c1b34e96c8b81cf92b602a",
        )

        upstream = pristine.decode()
        expected = upstream.replace(OLD, NEW, 1)
        self.assertEqual(upstream.count(OLD), 1)
        self.assertEqual(working.decode(), expected)

        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            expected.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(
            manifest["source_tree_sha"],
            "1b8d9722b0aebee3a8f250015e147d5138219677",
        )
        self.assertEqual(
            manifest["upstream_commit"],
            "d7567aadc84362a869f288fcf0bc54555db196e4",
        )
        self.assertEqual(
            manifest["abi_evidence_tree_sha"],
            "33d57846660f3c1c94d8fd5b66f64f44931a3b21",
        )
        self.assertEqual(
            manifest["abi_evidence_upstream_commit"],
            "03a56dc4c05a97809e6178f833a6a52ba7a1bf84",
        )

    def test_darwin_ppc64_macro_and_legacy_symbol_contract(self):
        darwin_h = DARWIN_H.read_text()
        self.assertIn(
            'if (!TARGET_64BIT) builtin_define ("__ppc__");',
            darwin_h,
        )
        self.assertIn(
            'if (TARGET_64BIT) builtin_define ("__ppc64__");',
            darwin_h,
        )

        source = WORKING.read_text()
        block = source.split("#if __ppc__ || __ppc64__", 1)[1].split("#endif", 1)[0]
        symbols = re.findall(
            r"FUNCTION_IN_LIBGCC_DYLIB_IN_10_4_THROUGH_10_5\(([^)]+)\)",
            block,
        )
        self.assertGreaterEqual(len(symbols), 10)

        legacy_map = set(DARWIN_105_MAP.read_text().splitlines())
        for symbol in symbols:
            self.assertIn("_" + symbol, legacy_map, symbol)

        ppc64_map = PPC64_MAP.read_text()
        for symbol in ("__gcc_qadd", "__gcc_qsub", "__gcc_qmul", "__gcc_qdiv"):
            self.assertIn(symbol, ppc64_map)

        t_darwin = T_DARWIN.read_text()
        self.assertIn("config/rs6000/darwin-tramp.asm", t_darwin)
        self.assertIn("config/rs6000/ppc64-fp.c", t_darwin)
        self.assertIn("config/rs6000/darwin-ldouble.c", t_darwin)
        self.assertIn(
            "SHLIB_MAPFILES += $(srcdir)/config/rs6000/libgcc-ppc64.ver",
            t_darwin,
        )
        self.assertIn(
            "SHLIB_VERPFX = $(srcdir)/config/rs6000/darwin-libgcc",
            t_darwin,
        )


if __name__ == "__main__":
    unittest.main()
