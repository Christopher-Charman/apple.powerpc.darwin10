"""Static source audit for Apple's unchanged man-14 PowerPC path."""
import json, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/man-14"; RR="src/releases/10.6.8/man-14"
TREE="affe3bcdd6d79d9bc06b7c6789677f9ebfb004bb"; M=ROOT/"patches/man-14-ppc-source-audit.json"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
class Man14PPCAudit(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
    def test_pinned(self):
        e={"Makefile":"148bb5ff60549ec1292ffe7fea4d01be8f12af21","man-1.6c.tar.gz":"803be3d23b0b31bdf5750fea3c665a4b1a7d5a29",
           "patches/configure.diff":"308a666b08169f0b6a18b11d587903327d54e052","patches/src__man.c.diff":"84758e3927e3d33f65b04fca63e5051743db4e3e"}
        for p,s in e.items(): self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),s,p)
    def test_wrapper(self):
        s=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("CoreOS/ReleaseControl/GNUSource.make",s); self.assertNotIn("ARCHS =",s); self.assertNotIn("VALID_ARCHS =",s)
    def test_no_intel_selector(self):
        for n in ("__i386__","__x86_64__"):
            p=subprocess.Popen(["git","grep","-n","-F",n,"HEAD","--",AR],cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,universal_newlines=True)
            out,_=p.communicate(); self.assertEqual(p.returncode,1,out)
    def test_manifest(self):
        m=json.loads(M.read_text(encoding="utf-8")); self.assertEqual(m["mutation"],"none"); self.assertFalse(m["architecture_review"]["intel_only_selector"])
if __name__=="__main__": unittest.main()
