"""Source-only guard for IOKitUser-514.16.50 PowerPC DeviceMIG generation."""

import difflib
import json
import os
import subprocess
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("IOKitUser-514.16.50/DeviceMIG.sh")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/IOKitUser-514.16.50-devicemig-ppc-arch.patch"
MANIFEST = ROOT / "patches/IOKitUser-514.16.50-devicemig-ppc-arch.json"


class IOKitUserDeviceMIGPowerPCTests(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()

        insertion = """# Preserve Apple's original Intel/embedded path, but select the matching
# MIG data model when this working tree is built for PowerPC.
MIGARCHS32=${ARCHS_STANDARD_32_BIT}
MIGARCHS64=${ARCHS_STANDARD_64_BIT}
case " ${ARCHS} " in
    *" ppc "*|*" ppc7400 "*|*" ppc970 "*|*" ppc64 "*)
        MIGARCHS32=ppc
        MIGARCHS64=ppc64
        ;;
esac

"""
        expected = upstream.replace("# which input files is newest.\n", insertion + "# which input files is newest.\n", 1)
        expected = expected.replace("ARCHS=${ARCHS_STANDARD_32_BIT}", "ARCHS=${MIGARCHS32}", 1)
        expected = expected.replace('if [ "${ARCHS_STANDARD_64_BIT}" ]', 'if [ "${MIGARCHS64}" ]', 1)
        expected = expected.replace("ARCHS=${ARCHS_STANDARD_64_BIT}", "ARCHS=${MIGARCHS64}", 1)
        self.assertEqual(working, expected)

        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

    def test_powerpc_and_non_powerpc_paths_are_explicit(self):
        text = WORKING.read_text()
        self.assertIn("MIGARCHS32=${ARCHS_STANDARD_32_BIT}", text)
        self.assertIn("MIGARCHS64=${ARCHS_STANDARD_64_BIT}", text)
        self.assertIn('case " ${ARCHS} " in', text)
        self.assertIn('ppc7400', text)
        self.assertIn('ppc970', text)
        self.assertIn('ppc64', text)
        self.assertIn("MIGARCHS32=ppc", text)
        self.assertIn("MIGARCHS64=ppc64", text)
        self.assertIn("ARCHS=${MIGARCHS32}", text)
        self.assertIn("ARCHS=${MIGARCHS64}", text)
        self.assertIn('-D__LP64__', text)

    def test_shell_syntax_and_provenance(self):
        subprocess.run(["bash", "-n", str(WORKING)], check=True)
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "94160a3426312298b83cf11c1715299891e5a70b")
        self.assertEqual(manifest["upstream_commit"], "6e5dd8cc074e51190c17b866d68b87e61467b839")
        self.assertEqual(manifest["leopard_reference_commit"], "cedec2f5d828435650d35946e522f374036d376f")


if __name__ == "__main__":
    unittest.main()
