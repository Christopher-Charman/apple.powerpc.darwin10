"""Static source audit for pb_makefiles-1001."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/pb_makefiles-1001"; RR="src/releases/10.6.8/pb_makefiles-1001"; TREE="9659e2f3d6037e88d4cb590a2cb7d420a28942b1"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
class PBMakefiles1001PPCAudit(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR),TREE); self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
 def test_rc_archs_drive_targets(self):
  s=(ROOT/AR/"common.make").read_text(encoding="latin-1"); self.assertIn("RC_ARCHS = $(ARCH)",s); self.assertIn("TARGET_ARCHS = $(RC_ARCHS)",s)
 def test_arch_flags_and_lipo(self):
  f=(ROOT/AR/"flags.make").read_text(encoding="latin-1"); i=(ROOT/AR/"implicitrules.make").read_text(encoding="latin-1")
  self.assertIn("ARCHFULL_RC_CFLAGS",f); self.assertIn("$(addprefix -arch ,$(ADJUSTED_TARGET_ARCHS))",f); self.assertIn("$(CC) -arch $(CURRENT_ARCH)",i); self.assertIn("$(LIPO) -create",i)
 def test_recursion_filters_without_intel_default(self):
  s=(ROOT/AR/"recursion.make").read_text(encoding="latin-1"); self.assertIn("ADJUSTED_TARGET_ARCHS",s); self.assertIn("INCLUDED_ARCHS",s); self.assertIn("EXCLUDED_ARCHS",s); self.assertNotIn("TARGET_ARCHS = i386",s); self.assertNotIn("TARGET_ARCHS = x86_64",s)
 def test_manifest(self):
  m=json.loads((ROOT/"patches/pb_makefiles-1001-ppc-source-audit.json").read_text()); self.assertEqual(m["mutation"],"none"); self.assertTrue(m["architecture_review"]["per_arch_compile"]); self.assertTrue(m["architecture_review"]["lipo_merge"])
if __name__=="__main__": unittest.main()
