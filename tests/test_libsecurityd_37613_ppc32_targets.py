"""Source-only guard for libsecurityd-37613 PPC32 target selection."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libsecurityd-37613"; RR="src/releases/10.6.8/libsecurityd-37613"; P="libsecurityd.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P; PATCH=ROOT/"patches/libsecurityd-37613-ppc32-targets.patch"; M=ROOT/"patches/libsecurityd-37613-ppc32-targets.json"
RT="0bd14968e63e1435440f2d85d144246e1ef6f47f"; RB="86dca8e13d9716ee5bfa9961e834ea1022e1b41b"; AT="d665ebca23e051a9ec1e5a1094e5360dc0debc78"
N=(("C27AD4200987FCDF001272E0","Development","securityd_client"),("C27AD4210987FCDF001272E0","Deployment","securityd_client"),("C27AD4220987FCDF001272E0","Default","securityd_client"),("C27AD4240987FCDF001272E0","Development","securityd_client"),("C27AD4250987FCDF001272E0","Deployment","securityd_client"),("C27AD4260987FCDF001272E0","Default","securityd_client"),("C27AD4280987FCDF001272E0","Development","securityd_server"),("C27AD4290987FCDF001272E0","Deployment","securityd_server"),("C27AD42A0987FCDF001272E0","Default","securityd_server"),("C27AD42C0987FCDF001272E0","Development","securityd_server"),("C27AD42D0987FCDF001272E0","Deployment","securityd_server"),("C27AD42E0987FCDF001272E0","Default","securityd_server"),("C2A788700B7AA65B00CFF85C","Development","ucspc"),("C2A788710B7AA65B00CFF85C","Deployment","ucspc"),("C2A788720B7AA65B00CFF85C","Default","ucspc"))
B=(("C27AD41C0987FCDF001272E0","Development"),("C27AD41D0987FCDF001272E0","Deployment"),("C27AD41E0987FCDF001272E0","Default"),("C27AD4300987FCDF001272E0","Development"),("C27AD4310987FCDF001272E0","Deployment"),("C27AD4320987FCDF001272E0","Default"),("C27AD4340987FCDF001272E0","Development"),("C27AD4350987FCDF001272E0","Deployment"),("C27AD4360987FCDF001272E0","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def blk(s,i,n): x=s.index("\t\t"+i+" /* "+n+" */ = {"); y=s.index("\n\t\t};",x); return s[x:y]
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
  for i,n,p in N:
   old=blk(e,i,n); new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1).replace("\t\t\t\tPRODUCT_NAME = "+p+";","\t\t\t\tPRODUCT_NAME = "+p+";\n\t\t\t\tVALID_ARCHS = ppc;",1); e=e.replace(old,new,1)
  self.assertEqual(a,e); p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P)); self.assertEqual(PATCH.read_text(),p)
 def test_boundaries(self):
  s=A.read_text(encoding="latin-1")
  for i,n,p in N:
   q=blk(s,i,n); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
  for i,n in B:
   q=blk(s,i,n); self.assertNotIn("ARCHS =",q); self.assertNotIn("VALID_ARCHS =",q)
 def test_project_only(self):
  a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
if __name__=="__main__": unittest.main()
