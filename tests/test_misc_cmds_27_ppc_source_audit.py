"""Static source audit for misc_cmds-27."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/misc_cmds-27"; RR="src/releases/10.6.8/misc_cmds-27"; TREE="2d43e5d298ccde7bb72df17fb2ea9d29c2909281"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
class MiscCmds27(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR),TREE); self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
 def test_build_paths(self):
  top=(ROOT/AR/"Makefile").read_text(encoding="latin-1"); self.assertIn("Standard/Standard.make",top)
  for n in ("calendar","leave","ncal","tsort","units"):
   s=(ROOT/AR/n/"Makefile").read_text(encoding="latin-1"); self.assertIn("bsd.prog.mk",s); self.assertNotIn("ARCHS =",s)
 def test_no_cpu_selectors(self):
  for n in ("__i386__","__x86_64__","__ppc__"):
   p=subprocess.Popen(["git","grep","-n","-F",n,"HEAD","--",AR],cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,universal_newlines=True); out,_=p.communicate(); self.assertEqual(p.returncode,1,out)
 def test_manifest(self):
  m=json.loads((ROOT/"patches/misc_cmds-27-ppc-source-audit.json").read_text()); self.assertEqual(m["mutation"],"none"); self.assertFalse(m["architecture_review"]["component_arch_override"])
if __name__=="__main__": unittest.main()
