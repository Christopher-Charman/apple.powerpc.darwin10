"""Static source audit for patch_cmds-11.1."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/patch_cmds-11.1"; RR="src/releases/10.6.8/patch_cmds-11.1"; TREE="a491e8396eddf283363ee1d6696ba2b1247df822"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
class PatchCmds111PPCAudit(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR),TREE); self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
 def test_wrapper(self):
  s=(ROOT/AR/"Makefile").read_text(encoding="latin-1"); self.assertIn("GNUSource.make",s); self.assertNotIn("ARCHS =",s); self.assertNotIn("VALID_ARCHS",s)
 def test_native_width_types(self):
  c=(ROOT/AR/"patch/configure.ac").read_text(encoding="latin-1"); h=(ROOT/AR/"patch/common.h").read_text(encoding="latin-1"); self.assertIn("AC_TYPE_OFF_T",c); self.assertIn("AC_TYPE_SIZE_T",c); self.assertIn("typedef off_t LINENUM",h)
 def test_final_delta(self):
  s=(ROOT/AR/"patch/pch.c").read_text(encoding="latin-1"); self.assertIn("size_t len = strlen (inname);",s); self.assertIn('strstr (inname, "/../")',s)
 def test_manifest(self):
  m=json.loads((ROOT/"patches/patch_cmds-11.1-ppc-source-audit.json").read_text()); self.assertEqual(m["mutation"],"none"); self.assertEqual(m["upstream_changed_files"],["patch/pch.c"])
if __name__=="__main__": unittest.main()
