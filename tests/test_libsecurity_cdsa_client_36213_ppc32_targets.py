"""Source-only guard for libsecurity_cdsa_client-36213 PPC32 targets."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/libsecurity_cdsa_client-36213"; RR="src/releases/10.6.8/libsecurity_cdsa_client-36213"; P="libsecurity_cdsa_client.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P; PATCH=ROOT/"patches/libsecurity_cdsa_client-36213-ppc32-targets.patch"; M=ROOT/"patches/libsecurity_cdsa_client-36213-ppc32-targets.json"
RT="dd1b05fa9f83e2e78a6f3543aabbe9fc6addb383"; RB="5b8e46e216c4ffab074afe68d35ee0b9d6b9e588"; AT="ae3573361b1426dcc3f5c8c1e8da19c8c9772395"
N=(("C27AD2CF0987FCDD001272E0","Development"),("C27AD2D00987FCDD001272E0","Deployment"),("C27AD2D10987FCDD001272E0","Default"),("C27AD2D30987FCDD001272E0","Development"),("C27AD2D40987FCDD001272E0","Deployment"),("C27AD2D50987FCDD001272E0","Default"))
PC=(("C27AD2D70987FCDD001272E0","Development"),("C27AD2D80987FCDD001272E0","Deployment"),("C27AD2D90987FCDD001272E0","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def b(s,i,n): x=s.index("\t\t"+i+" /* "+n+" */ = {"); y=s.index("\n\t\t};",x); return s[x:y]
def blobs(t):
 o={}
 for l in g("ls-tree","-r",t).splitlines():
  m,p=l.split("\t",1); mode,k,sha=m.split()
  if k=="blob": o[p]=(mode,sha)
 return o
class T(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB); self.assertEqual(g("rev-parse","HEAD:"+AR),AT); self.assertEqual(json.loads(M.read_text())["active_tree_sha"],AT)
 def test_delta(self):
  r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
  for i,n in N:
   old=b(e,i,n); new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1).replace("\t\t\t\tPRODUCT_NAME = security_cdsa_client;","\t\t\t\tPRODUCT_NAME = security_cdsa_client;\n\t\t\t\tVALID_ARCHS = ppc;",1); e=e.replace(old,new,1)
  self.assertEqual(a,e); p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P)); self.assertEqual(PATCH.read_text(),p)
 def test_boundaries(self):
  s=A.read_text(encoding="latin-1")
  for i,n in N:
   q=b(s,i,n); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
  self.assertIn("nopic",b(s,"C27AD2D40987FCDD001272E0","Deployment")); self.assertIn("nopic",b(s,"C27AD2D50987FCDD001272E0","Default"))
  for i,n in PC:
   q=b(s,i,n); self.assertNotIn("ARCHS =",q); self.assertNotIn("VALID_ARCHS =",q)
 def test_project_only(self):
  a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
if __name__=="__main__": unittest.main()
