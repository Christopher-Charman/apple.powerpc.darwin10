"""Static source audit for Apple's unchanged nano-5 PowerPC path."""
import json,subprocess,tarfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/nano-5"; RR="src/releases/10.6.8/nano-5"; TREE="8e89e8dd255729bfc141d768bf51628afd0f40cd"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def member(tf,suffix):
 n=next(x for x in tf.getnames() if x.endswith(suffix)); return tf.extractfile(n).read().decode("latin-1")
class Nano5PPCAudit(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR),TREE); self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
 def test_pinned(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR+"/Makefile"),"6603dae83a0272020a8875c2514512c83e585cb5")
  self.assertEqual(g("rev-parse","HEAD:"+AR+"/nano-2.0.6.tar.gz"),"9407295e25b72ba9ab5a42368ff3a6c9a9ea6501")
  self.assertEqual(g("rev-parse","HEAD:"+AR+"/patches/configure.diff"),"a1040286c5f2f44e6fb37083d578382c6424e39a")
 def test_wrapper(self):
  s=(ROOT/AR/"Makefile").read_text(encoding="latin-1"); self.assertIn("GNUSource.make",s); self.assertNotIn("ARCHS =",s); self.assertNotIn("VALID_ARCHS =",s)
 def test_packaged_platform_detection(self):
  with tarfile.open(str(ROOT/AR/"nano-2.0.6.tar.gz"),"r:gz") as tf:
   guess=member(tf,"/config.guess"); sub=member(tf,"/config.sub"); ac=member(tf,"/configure.ac")
  self.assertIn("*:Darwin:*:*)",guess); self.assertIn("UNAME_PROCESSOR=powerpc",guess)
  self.assertIn("powerpc | powerpc64",sub); self.assertIn("-darwin*",sub)
  for n in ("AC_C_BIGENDIAN","AC_CHECK_SIZEOF","WORDS_BIGENDIAN"): self.assertNotIn(n,ac)
 def test_manifest(self):
  m=json.loads((ROOT/"patches/nano-5-ppc-source-audit.json").read_text()); self.assertEqual(m["mutation"],"none"); self.assertTrue(m["architecture_review"]["gnu_config_powerpc"])
if __name__=="__main__": unittest.main()
