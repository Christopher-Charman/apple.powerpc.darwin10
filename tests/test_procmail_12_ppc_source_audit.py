"""Static source audit for procmail-12."""
import json,subprocess,tarfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/procmail-12"; RR="src/releases/10.6.8/procmail-12"; TREE="960edda5ca22be7ee9e314e3360cb0c149b89084"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def member(tf,suffix):
 n=next(x for x in tf.getnames() if x.endswith(suffix)); return tf.extractfile(n).read().decode("latin-1")
class Procmail12PPCAudit(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR),TREE); self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
 def test_wrapper_inherits_xbs_architecture(self):
  s=(ROOT/AR/"Makefile").read_text(encoding="latin-1"); self.assertIn("ReleaseControl/Common.make",s); self.assertNotIn("ARCHS =",s); self.assertNotIn("VALID_ARCHS",s)
 def test_packaged_source_uses_native_width_types(self):
  with tarfile.open(str(ROOT/AR/"procmail-3.22.tar.gz"),"r:gz") as tf:
   ac=member(tf,"/src/autoconf"); lock=member(tf,"/src/locking.c"); mem=member(tf,"/src/memblk.c")
  self.assertIn("Testing for void*, size_t, off_t, pid_t, time_t, mode_t, uid_t & gid_t",ac)
  self.assertIn("off_t oldlockoffset",lock); self.assertIn("size_t",mem); self.assertIn("(off_t)0",mem)
 def test_patch_stack_has_no_cpu_narrowing(self):
  for needle in ("__i386__","__x86_64__","__ppc__","-arch i386","-arch x86_64"):
   p=subprocess.Popen(["git","grep","-n","-F","-e",needle,"HEAD","--",AR+"/patches"],cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,universal_newlines=True); out,_=p.communicate(); self.assertEqual(p.returncode,1,out)
 def test_manifest(self):
  m=json.loads((ROOT/"patches/procmail-12-ppc-source-audit.json").read_text()); self.assertEqual(m["mutation"],"none"); self.assertTrue(m["architecture_review"]["native_off_t"]); self.assertTrue(m["architecture_review"]["native_size_t"])
if __name__=="__main__": unittest.main()
