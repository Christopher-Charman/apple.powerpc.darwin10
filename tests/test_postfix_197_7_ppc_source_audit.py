"""Static source audit for postfix-197.7."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/postfix-197.7"; RR="src/releases/10.6.8/postfix-197.7"; TREE="0c34bfc467eb3547b534416a9808a79af38133ec"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
class Postfix1977PPCAudit(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR),TREE); self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
 def test_wrapper_propagates_xbs_flags(self):
  s=(ROOT/AR/"Makefile").read_text(encoding="latin-1"); self.assertIn("CFLAGS=-mdynamic-no-pic -Os $(RC_CFLAGS)",s); self.assertIn('makefiles OPT=',s); self.assertNotIn("VALID_ARCHS",s)
 def test_network_order(self):
  m=(ROOT/AR/"postfix/src/milter/milter8.c").read_text(encoding="latin-1"); n=(ROOT/AR/"postfix/src/global/mynetworks.c").read_text(encoding="latin-1")
  self.assertIn("htonl()",m); self.assertIn("ntohl(len)",m); self.assertIn("htonl(addr & mask)",n); self.assertIn("ntohl(",n)
 def test_no_cpu_selector(self):
  for needle in ("__i386__","__x86_64__","__ppc__"):
   p=subprocess.Popen(["git","grep","-n","-F",needle,"HEAD","--",AR+"/postfix"],cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,universal_newlines=True); out,_=p.communicate(); self.assertEqual(p.returncode,1,out)
 def test_manifest(self):
  m=json.loads((ROOT/"patches/postfix-197.7-ppc-source-audit.json").read_text()); self.assertEqual(m["mutation"],"none"); self.assertTrue(m["architecture_review"]["xbs_rc_cflags_to_opt"])
if __name__=="__main__": unittest.main()
