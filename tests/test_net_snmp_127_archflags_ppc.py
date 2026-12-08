"""Source-only guard for net_snmp-127 PowerPC ARCHFLAGS propagation."""
import difflib
import json
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/net_snmp-127"
RR="src/releases/10.6.8/net_snmp-127"
P="Makefile"
RELEASE_TREE="04dacf06c43ce7f564e8529779d9a76f6d0e3ba4"
ACTIVE_TREE="5a9d10ba04539bad143758583c5731a43d6c0b09"
RELEASE_BLOB="deb878677a3f3fcb690105395c6581b176c74538"
ACTIVE_BLOB="ed6f0dfae8f8f504adba349cd8ec1d88a6d635c5"
PATCH=ROOT/"patches/net_snmp-127-archflags-ppc.patch"
MANIFEST=ROOT/"patches/net_snmp-127-archflags-ppc.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

class NetSNMP127ArchflagsPPC(unittest.TestCase):
    def test_exact_tree_and_blob_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),RELEASE_TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),ACTIVE_TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RELEASE_BLOB)
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+P),ACTIVE_BLOB)

    def test_only_makefile_changes(self):
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR).splitlines(),[P])

    def test_exact_one_line_correction(self):
        r=(ROOT/RR/P).read_text(encoding="latin-1")
        a=(ROOT/AR/P).read_text(encoding="latin-1")
        old="\tARCHFLAGS=$(RC_CLFLAGS)"
        new="\tARCHFLAGS=$(RC_CFLAGS)"
        self.assertIn(old,r)
        self.assertNotIn(new,r)
        self.assertEqual(a,r.replace(old,new,1))
        diff="".join(difflib.unified_diff(
            r.splitlines(keepends=True),a.splitlines(keepends=True),
            fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P))
        self.assertEqual(PATCH.read_text(encoding="utf-8"),diff)
        added=[x for x in diff.splitlines() if x.startswith("+") and not x.startswith("+++ ")]
        removed=[x for x in diff.splitlines() if x.startswith("-") and not x.startswith("--- ")]
        self.assertEqual(len(added),1)
        self.assertEqual(len(removed),1)

    def test_snow_ppc_default_is_preserved(self):
        s=(ROOT/AR/P).read_text(encoding="latin-1")
        self.assertIn("Default_AARCHFLAGS = -arch ppc -arch i386  -arch x86_64",s)
        self.assertIn("--with-perl-modules",s)
        self.assertIn("ARCHFLAGS=$(RC_CFLAGS)",s)
        self.assertNotIn("ARCHFLAGS=$(RC_CLFLAGS)",s)

    def test_universal_build_patch_remains_pinned(self):
        self.assertEqual(
            g("rev-parse","HEAD:"+AR+"/patches/universal_builds.patch"),
            "6b8df2d5635301357ce3b950cb27a3812e2da659")

    def test_manifest_pins_later_apple_confirmation(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"correct-rc-cflags-archflags-propagation")
        self.assertEqual(m["later_apple_reference"]["corrected_assignment"],"ARCHFLAGS=$(RC_CFLAGS)")
        self.assertEqual(m["architecture_review"]["snow_default_archflags"],["ppc","i386","x86_64"])
        self.assertTrue(m["architecture_review"]["ppc_default_preserved"])
        self.assertTrue(m["architecture_review"]["later_intel_only_default_not_backported"])

if __name__=="__main__":
    unittest.main()
