"""Static source audit for Apple's unchanged mailman-132.2 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/mailman-132.2"; RR="src/releases/10.6.8/mailman-132.2"
TREE="8ae12f07d44f91bbabf5258a3eddab0c49d07da9"
M=ROOT/"patches/mailman-132.2-ppc-source-audit.json"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class Mailman1322PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_package_and_patch_blobs(self):
        expected={
          "Makefile":"351442025af2510d3d5e597b243635f1812722d1",
          "Mailman.Bin/mailman-2.1.14.tgz":"56e262c2ccaa6e73c1e3086a3f095fb85522172c",
          "Mailman.Patch/apple-mods.diff":"a81de018492a1c7386770814c600c81d25ab2a25",
          "Mailman.Patch/mailman-python-26-deprecation-md5-sha.diff":"359f5369daa5c75fddaeda437344d71af00b30c1",
        }
        for p,sha in expected.items(): self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),sha,p)

    def test_wrapper_passes_xbs_architecture_flags(self):
        s=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("RC_ARCHS=",s)
        self.assertIn('BI_RC_CFLAGS="$(RC_CFLAGS)"',s)
        self.assertNotIn("RC_ARCHS=i386",s)
        self.assertNotIn("RC_ARCHS=x86_64",s)

    def test_apple_patch_propagates_native_cflags(self):
        s=(ROOT/AR/"Mailman.Patch/apple-mods.diff").read_text(encoding="latin-1")
        self.assertIn("$(BI_RC_CFLAGS)",s)
        self.assertIn('CFLAGS="$(BI_RC_CFLAGS)"',s)
        for n in ("__i386__","__x86_64__","-arch i386","-arch x86_64"):
            self.assertNotIn(n,s)

    def test_manifest_classifies_no_mutation(self):
        m=json.loads(M.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["wrapper_passes_rc_cflags"])
        self.assertTrue(m["architecture_review"]["extension_cflags_include_bi_rc_cflags"])
        self.assertFalse(m["architecture_review"]["intel_only_selector"])

if __name__=="__main__": unittest.main()
