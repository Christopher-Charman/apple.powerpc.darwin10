"""Source-only guard for libsecurity_ssl-40581 PPC32 target selection."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/libsecurity_ssl-40581"; RR="src/releases/10.6.8/libsecurity_ssl-40581"; P="libsecurity_ssl.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P; PATCH=ROOT/"patches/libsecurity_ssl-40581-ppc32-targets.patch"; M=ROOT/"patches/libsecurity_ssl-40581-ppc32-targets.json"
RT="5d6021ba0818869af8cdade05dd58e3096fe3e48"; RB="d424c3cd8aa95b78619dcdeef67305bcef366103"; AT="7511d946fb85bf726112f229d9f3247445f1db64"
N=(("C27AD3FD0987FCDF001272E0","Development"),("C27AD3FE0987FCDF001272E0","Deployment"),("C27AD3FF0987FCDF001272E0","Default"),("C27AD4010987FCDF001272E0","Development"),("C27AD4020987FCDF001272E0","Deployment"),("C27AD4030987FCDF001272E0","Default")); PC=(("C27AD4050987FCDF001272E0","Development"),("C27AD4060987FCDF001272E0","Deployment"),("C27AD4070987FCDF001272E0","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def b(s,i,n): x=s.index("\t\t"+i+" /* "+n+" */ = {"); y=s.index("\n\t\t};",x); return s[x:y]
def blobs(t):
 o={}
 for l in g("ls-tree","-r",t).splitlines():
  m,p=l.split("\t",1); mode,k,sha=m.split();
  if k=="blob": o[p]=(mode,sha)
 return o
class T(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB); self.assertEqual(g("rev-parse","HEAD:"+AR),AT); self.assertEqual(json.loads(M.read_text())["active_tree_sha"],AT)
 def test_delta(self):
  r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
  for i,n in N:
   old=b(e,i,n); new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1).replace("\t\t\t\tPRODUCT_NAME = security_ssl;","\t\t\t\tPRODUCT_NAME = security_ssl;\n\t\t\t\tVALID_ARCHS = ppc;",1); e=e.replace(old,new,1)
  self.assertEqual(a,e); p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P)); self.assertEqual(PATCH.read_text(),p)
 def test_boundaries(self):
  s=A.read_text(encoding="latin-1")
  for i,n in N:
   q=b(s,i,n); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
  for i,n in PC:
   q=b(s,i,n); self.assertNotIn("ARCHS =",q); self.assertNotIn("VALID_ARCHS =",q)
 def test_project_only(self):
  a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
if __name__=="__main__": unittest.main()
