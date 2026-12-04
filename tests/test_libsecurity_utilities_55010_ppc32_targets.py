"""Source-only guard for libsecurity_utilities-55010 PPC32 target selection."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libsecurity_utilities-55010"; RR="src/releases/10.6.8/libsecurity_utilities-55010"; P="libsecurity_utilities.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P; PATCH=ROOT/"patches/libsecurity_utilities-55010-ppc32-targets.patch"; M=ROOT/"patches/libsecurity_utilities-55010-ppc32-targets.json"
RT="ac77b4bbcfdcf67d2401aa3fc37207806467ba42"; RB="5bb1f0a09509925445aad20dab328e4eeb3a8bcd"; AT="f0a2f2a27808c95a96a927733dfb7643fe659b6b"
N=(("C27AD40B0987FCDF001272E0","Development"),("C27AD40C0987FCDF001272E0","Deployment"),("C27AD40D0987FCDF001272E0","normal with debug"),("C27AD40E0987FCDF001272E0","Default"),("C27AD4100987FCDF001272E0","Development"),("C27AD4110987FCDF001272E0","Deployment"),("C27AD4120987FCDF001272E0","normal with debug"),("C27AD4130987FCDF001272E0","Default"))
PC=(("C27AD4150987FCDF001272E0","Development"),("C27AD4160987FCDF001272E0","Deployment"),("C27AD4170987FCDF001272E0","normal with debug"),("C27AD4180987FCDF001272E0","Default"))
AG=(("C2C9C69E0CECBE8500B3FE07","Development"),("C2C9C69F0CECBE8500B3FE07","Deployment"),("C2C9C6A00CECBE8500B3FE07","normal with debug"),("C2C9C6A10CECBE8500B3FE07","Default"))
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
   old=b(e,i,n); new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1).replace("\t\t\t\tPRODUCT_NAME = security_utilities;","\t\t\t\tPRODUCT_NAME = security_utilities;\n\t\t\t\tVALID_ARCHS = ppc;",1); e=e.replace(old,new,1)
  self.assertEqual(a,e); p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P)); self.assertEqual(PATCH.read_text(),p)
 def test_boundaries(self):
  s=A.read_text(encoding="latin-1")
  for i,n in N:
   q=b(s,i,n); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
  for i,n in PC+AG:
   q=b(s,i,n); self.assertNotIn("ARCHS =",q); self.assertNotIn("VALID_ARCHS =",q)
 def test_project_only(self):
  a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
if __name__=="__main__": unittest.main()
