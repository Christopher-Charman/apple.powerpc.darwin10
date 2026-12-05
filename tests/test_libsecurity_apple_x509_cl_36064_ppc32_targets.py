"""Source-only guard for libsecurity_apple_x509_cl-36064 PPC32 targets."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/libsecurity_apple_x509_cl-36064"; RR="src/releases/10.6.8/libsecurity_apple_x509_cl-36064"; P="libsecurity_apple_x509_cl.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P; PATCH=ROOT/"patches/libsecurity_apple_x509_cl-36064-ppc32-targets.patch"; M=ROOT/"patches/libsecurity_apple_x509_cl-36064-ppc32-targets.json"
RT="aaa6b8c436199510aa6694d4ac95067ec62575db"; RB="20d9ca1ebadc3591fdd4d6dde3acc0d816585ab8"; AT="275a5053847657fbbd464d3cfce7d5e26001bc3a"
N=(("C27AD2820987FCDC001272E0","Development","security_apple_x509_cl"),("C27AD2830987FCDC001272E0","Deployment","security_apple_x509_cl"),("C27AD2840987FCDC001272E0","Default","security_apple_x509_cl"),("C27AD2860987FCDC001272E0","Development","security_apple_x509_cl"),("C27AD2870987FCDC001272E0","Deployment","security_apple_x509_cl"),("C27AD2880987FCDC001272E0","Default","security_apple_x509_cl"),("C27AD28A0987FCDC001272E0","Development","apple_x509_cl"),("C27AD28B0987FCDC001272E0","Deployment","apple_x509_cl"),("C27AD28C0987FCDC001272E0","Default","apple_x509_cl"))
PC=(("C27AD28E0987FCDC001272E0","Development"),("C27AD28F0987FCDC001272E0","Deployment"),("C27AD2900987FCDC001272E0","Default"))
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
  for i,n,product in N:
   old=b(e,i,n); new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1).replace("\t\t\t\tPRODUCT_NAME = "+product+";","\t\t\t\tPRODUCT_NAME = "+product+";\n\t\t\t\tVALID_ARCHS = ppc;",1); e=e.replace(old,new,1)
  self.assertEqual(a,e); p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P)); self.assertEqual(PATCH.read_text(),p)
 def test_boundaries(self):
  s=A.read_text(encoding="latin-1")
  for i,n,product in N:
   q=b(s,i,n); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1); self.assertIn("PRODUCT_NAME = "+product+";",q)
  for i,n in PC:
   q=b(s,i,n); self.assertNotIn("ARCHS =",q); self.assertNotIn("VALID_ARCHS =",q)
 def test_project_only(self):
  a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
if __name__=="__main__": unittest.main()
