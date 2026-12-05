"""Source-only guard for libsecurity_apple_x509_tp-55006 PPC32 targets."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/libsecurity_apple_x509_tp-55006"; RR="src/releases/10.6.8/libsecurity_apple_x509_tp-55006"; P="libsecurity_apple_x509_tp.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P; PATCH=ROOT/"patches/libsecurity_apple_x509_tp-55006-ppc32-targets.patch"; M=ROOT/"patches/libsecurity_apple_x509_tp-55006-ppc32-targets.json"
RT="1b2487af9b899eda1e74230ebf123d7e91d3973f"; RB="a7e412d6bc5d08096b99737537f337b0557cdb27"; AT="836b7ed4b641db648b6ddd90abca534a0252905b"
N=(("C27AD2940987FCDD001272E0","Development"),("C27AD2950987FCDD001272E0","Deployment"),("C27AD2960987FCDD001272E0","Default"),("C27AD2980987FCDD001272E0","Development"),("C27AD2990987FCDD001272E0","Deployment"),("C27AD29A0987FCDD001272E0","Default"))
PC=(("C27AD29C0987FCDD001272E0","Development"),("C27AD29D0987FCDD001272E0","Deployment"),("C27AD29E0987FCDD001272E0","Default"))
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
   old=b(e,i,n); new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1).replace("\t\t\t\tPRODUCT_NAME = security_apple_x509_tp;","\t\t\t\tPRODUCT_NAME = security_apple_x509_tp;\n\t\t\t\tVALID_ARCHS = ppc;",1); e=e.replace(old,new,1)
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
