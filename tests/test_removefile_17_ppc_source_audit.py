"""Static source audit for Apple's unchanged removefile-17 PowerPC path."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/removefile-17"; RR="src/releases/10.6.8/removefile-17"; TREE="e5faf2488b2b06dc496cf5685aa8565d43e18700"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
class Removefile17PPCAudit(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR),TREE); self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
 def test_build_path(self):
  s=(ROOT/AR/"Makefile").read_text(encoding="latin-1"); self.assertIn("BSDCommon.make",s); self.assertNotIn("ARCHS =",s); self.assertNotIn("VALID_ARCHS",s)
 def test_width_types(self):
  p=(ROOT/AR/"removefile_priv.h").read_text(encoding="latin-1"); h=(ROOT/AR/"checkint.h").read_text(encoding="latin-1")
  self.assertIn("off_t random_bytes_read",p); self.assertIn("off_t file_size",p); self.assertIn("uint32_t buffsize",p)
  for token in ("int32_t","uint32_t","int64_t","uint64_t"): self.assertIn(token,h)
 def test_no_cpu_or_endian_selector(self):
  for needle in ("__i386__","__x86_64__","__ppc__","__ppc64__","OSSwap"):
   p=subprocess.Popen(["git","grep","-n","-F",needle,"HEAD","--",AR],cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,universal_newlines=True); out,_=p.communicate(); self.assertEqual(p.returncode,1,out)
 def test_manifest(self):
  m=json.loads((ROOT/"patches/removefile-17-ppc-source-audit.json").read_text()); self.assertEqual(m["mutation"],"none"); self.assertTrue(m["architecture_review"]["native_off_t"]); self.assertFalse(m["architecture_review"]["endian_specific_representation"])
if __name__=="__main__": unittest.main()
