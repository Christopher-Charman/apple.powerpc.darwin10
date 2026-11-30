"""Source-only guard for Libcpp_kext-8 PPC64 Deployment restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("Libcpp_kext-8/Libcpp_kext.xcodeproj/project.pbxproj")
PRISTINE = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/Libcpp_kext-8-ppc64-deployment.patch"
MANIFEST = ROOT / "patches/Libcpp_kext-8-ppc64-deployment.json"
LIBKERN_EXPORTS = ROOT / "src/powerpc/xnu-1504.15.3/config/Libkern.exports"
OSRUNTIME = ROOT / "src/powerpc/xnu-1504.15.3/libkern/c++/OSRuntime.cpp"
NEW_ARRAY = ROOT / "src/powerpc/Libcpp_kext-8/new_opv.cc"
DEL_ARRAY = ROOT / "src/powerpc/Libcpp_kext-8/del_opv.cc"

OLD = """\t\t\t\tARCHS = (
\t\t\t\t\tppc,
\t\t\t\t\ti386,
\t\t\t\t\tx86_64,
\t\t\t\t);
"""
NEW = """\t\t\t\tARCHS = (
\t\t\t\t\tppc,
\t\t\t\t\tppc64,
\t\t\t\t\ti386,
\t\t\t\t\tx86_64,
\t\t\t\t);
"""


class LibcppKextPPC64DeploymentTests(unittest.TestCase):
    def test_exact_project_delta_and_patch(self):
        pristine = PRISTINE.read_text()
        working = WORKING.read_text()
        self.assertEqual(pristine.count(OLD), 1)
        self.assertEqual(working, pristine.replace(OLD, NEW, 1))

        expected = "".join(difflib.unified_diff(
            pristine.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "f2a3d7d3b443cfe055c40d4ba0f765c59ef8e046")
        self.assertEqual(manifest["upstream_commit"], "03e204fc796ae1324ef992942a6339c110e48e11")

    def test_ppc64_uses_kernel_runtime_model(self):
        exports = LIBKERN_EXPORTS.read_text()
        runtime = OSRUNTIME.read_text()
        new_array = NEW_ARRAY.read_text()
        del_array = DEL_ARRAY.read_text()

        for symbol in ("__Znwm", "__Znam", "__ZdlPv", "__ZdaPv", "_kern_os_malloc"):
            self.assertIn(symbol, exports)
        self.assertIn("operator new(size_t size)", runtime)
        self.assertIn("operator new[](unsigned long sz)", runtime)
        self.assertIn("operator delete(void * addr)", runtime)
        self.assertIn("operator delete[](void * ptr)", runtime)

        self.assertIn("#if defined(__i386__) || defined(__ppc__)", new_array)
        self.assertIn("#if defined(__i386__) || defined(__ppc__)", del_array)
        self.assertIn("Defined in the kernel for 10.6 and later for all architectures", new_array)
        self.assertIn("Defined in the kernel for 10.6 and later for all architectures", del_array)


if __name__ == "__main__":
    unittest.main()
