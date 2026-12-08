"""Static source audit for pcre-4.2."""
import json,subprocess,tarfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/pcre-4.2"; RR="src/releases/10.6.8/pcre-4.2"; TREE="5fecf72261e32a5dc482e153e3b2244a0651889f"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def member(tf,suffix):
 n=next(x for x in tf.getnames() if x.endswith(suffix)); return tf.extractfile(n).read().decode("latin-1")
class PCRE42PPCAudit(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR),TREE); self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
 def test_wrapper(self):
  s=(ROOT/AR/"Makefile").read_text(encoding="latin-1"); self.assertIn("ReleaseControl/Common.make",s); self.assertNotIn("ARCHS =",s); self.assertNotIn("VALID_ARCHS",s)
 def test_powerpc_and_cross_endian_source(self):
  with tarfile.open(str(ROOT/AR/"pcre-7.9.tar.bz2"),"r:bz2") as tf:
   guess=member(tf,"/config.guess"); sub=member(tf,"/config.sub"); flip=member(tf,"/pcre_try_flipped.c"); ex=member(tf,"/pcre_exec.c")
  self.assertIn("UNAME_PROCESSOR=powerpc",guess); self.assertIn("powerpc | powerpc64",sub)
  self.assertIn("opposite endianness",flip); self.assertIn("different endianness",ex)
 def test_pinned_manifest(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR+"/Makefile"),"98b4f745ebece1afdc5c7a21b1c438080f2166a4")
  self.assertEqual(g("rev-parse","HEAD:"+AR+"/pcre-7.9.tar.bz2"),"9dd36842d45411ab5c5d9ad0fac3c2c0a6552a55")
  m=json.loads((ROOT/"patches/pcre-4.2-ppc-source-audit.json").read_text()); self.assertEqual(m["mutation"],"none"); self.assertTrue(m["architecture_review"]["opposite_endian_compiled_patterns"])
if __name__=="__main__": unittest.main()
