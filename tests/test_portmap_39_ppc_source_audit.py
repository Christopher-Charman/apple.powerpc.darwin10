"""Static source audit for portmap-39."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/portmap-39"; RR="src/releases/10.6.8/portmap-39"; TREE="e1e510db6a42f0694a26a88e72d8de7c89a714a0"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
class Portmap39PPCAudit(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR),TREE); self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
 def test_build_path(self):
  s=(ROOT/AR/"Makefile").read_text(encoding="latin-1"); self.assertIn("BSDCommon.make",s); self.assertNotIn("ARCHS =",s); self.assertNotIn("VALID_ARCHS",s)
 def test_network_order(self):
  p=(ROOT/AR/"portmap.c").read_text(encoding="latin-1"); c=(ROOT/AR/"pmap_check.c").read_text(encoding="latin-1"); self.assertIn("htons(PMAPPORT)",p); self.assertIn("ntohs((a)->sin_port)",c)
 def test_no_cpu_selector(self):
  for n in ("__i386__","__x86_64__","__ppc__"):
   p=subprocess.Popen(["git","grep","-n","-F",n,"HEAD","--",AR],cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,universal_newlines=True); out,_=p.communicate(); self.assertEqual(p.returncode,1,out)
 def test_manifest(self):
  m=json.loads((ROOT/"patches/portmap-39-ppc-source-audit.json").read_text()); self.assertEqual(m["mutation"],"none"); self.assertTrue(m["architecture_review"]["network_order_ports"])
if __name__=="__main__": unittest.main()
