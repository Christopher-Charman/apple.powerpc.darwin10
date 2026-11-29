"""Source-only guard for JavaScriptCore-7533.20.20 Snow Leopard PowerPC architecture selection."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
COMPONENT = "JavaScriptCore-7533.20.20"
RELATIVE = Path("JavaScriptCore-7533.20.20/Configurations/DebugRelease.xcconfig")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
COMPONENT_ROOT = ROOT / "src/powerpc" / COMPONENT
PATCH = ROOT / "patches/JavaScriptCore-7533.20.20-ppc-debugrelease-arch.patch"
MANIFEST = ROOT / "patches/JavaScriptCore-7533.20.20-ppc-debugrelease-arch.json"
OLD = "ARCHS_macosx_1060 = $(ARCHS_STANDARD_32_64_BIT);"
NEW = "ARCHS_macosx_1060 = ppc ppc64 $(ARCHS_STANDARD_32_64_BIT);"


class WebKitFamilyPowerPCArchitectureTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(upstream.count(OLD), 1)
        self.assertEqual(working, upstream.replace(OLD, NEW, 1))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "1363ec942d4789b195c8b541715983b3a392490b")
        self.assertEqual(manifest["upstream_commit"], "8d532c657322c00ed86263e6cb934a4c30123e81")
        self.assertEqual(manifest["predecessor_tag"], "JavaScriptCore-6531.5")
        self.assertEqual(manifest["predecessor_commit"], "088a0565e25d0530e41047f5d01223e3b9cb599a")

    def test_existing_ppc_contracts_match_1060_selection(self):
        config = WORKING.read_text()
        base = (COMPONENT_ROOT / "Configurations/Base.xcconfig").read_text()
        exports = (COMPONENT_ROOT / "Configurations/JavaScriptCore.xcconfig").read_text()
        self.assertIn(NEW, config)
        self.assertIn("VALID_ARCHS = i386 ppc x86_64 ppc64 $(ARCHS_UNIVERSAL_IPHONE_OS);", base)
        self.assertIn("EXPORTED_SYMBOLS_FILE_ppc = JavaScriptCore.exp;", exports)
        self.assertIn("EXPORTED_SYMBOLS_FILE_ppc64 = $(BUILT_PRODUCTS_DIR)/DerivedSources/JavaScriptCore/JavaScriptCore.LP64.exp;", exports)
        self.assertIn("$(ARCHS_STANDARD_32_64_BIT)", NEW)


if __name__ == "__main__":
    unittest.main()
