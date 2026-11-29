"""Source-only guard for WebCore-7533.21.1 Snow Leopard PowerPC architecture selection."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
COMPONENT = "WebCore-7533.21.1"
RELATIVE = Path("WebCore-7533.21.1/Configurations/DebugRelease.xcconfig")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
COMPONENT_ROOT = ROOT / "src/powerpc" / COMPONENT
PATCH = ROOT / "patches/WebCore-7533.21.1-ppc-debugrelease-arch.patch"
MANIFEST = ROOT / "patches/WebCore-7533.21.1-ppc-debugrelease-arch.json"
OLD = "ARCHS_1060 = $(ARCHS_STANDARD_32_64_BIT);"
NEW = "ARCHS_1060 = ppc ppc64 $(ARCHS_STANDARD_32_64_BIT);"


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
        self.assertEqual(manifest["source_tree_sha"], "4520069ae8765a652c9793cd09a8f760e00c33e2")
        self.assertEqual(manifest["upstream_commit"], "e59c84f075591d8b912deb5adad17f1a26e96233")
        self.assertEqual(manifest["predecessor_tag"], "WebCore-6531.9")
        self.assertEqual(manifest["predecessor_commit"], "b4d3f88963e7e250e40aeaa3861f9e0153ba7e69")

    def test_existing_ppc_contracts_match_1060_selection(self):
        config = WORKING.read_text()
        base = (COMPONENT_ROOT / "Configurations/Base.xcconfig").read_text()
        exports = (COMPONENT_ROOT / "Configurations/WebCore.xcconfig").read_text()
        self.assertIn(NEW, config)
        self.assertIn("VALID_ARCHS = i386 ppc x86_64 ppc64;", base)
        self.assertIn("EXPORTED_SYMBOLS_FILE_ppc = $(BUILT_PRODUCTS_DIR)/DerivedSources/WebCore/WebCore.exp;", exports)
        self.assertIn("EXPORTED_SYMBOLS_FILE_ppc64 = $(BUILT_PRODUCTS_DIR)/DerivedSources/WebCore/WebCore.LP64.exp;", exports)
        self.assertIn("$(ARCHS_STANDARD_32_64_BIT)", NEW)


if __name__ == "__main__":
    unittest.main()
