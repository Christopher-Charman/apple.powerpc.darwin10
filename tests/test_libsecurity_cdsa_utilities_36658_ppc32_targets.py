"""Source-only guard for libsecurity_cdsa_utilities-36658 PPC32 targets."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libsecurity_cdsa_utilities-36658"; RR="src/releases/10.6.8/libsecurity_cdsa_utilities-36658"; P="libsecurity_cdsa_utilities.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P; PATCH=ROOT/"patches/libsecurity_cdsa_utilities-36658-ppc32-targets.patch"; M=ROOT/"patches/libsecurity_cdsa_utilities-36658-ppc32-targets.json"
RT="1cf25a29f8e1854a8fd01183afbdfb31b80e8dd4"; RB="272a04c70ddf7604ac1500c8660cf5497b9fc6b1"; AT="94a393d1f11b8d029956961d447e5b6c7de4f607"
N=(("C27AD2EF0987FCDD001272E0","Development"),("C27AD2F00987FCDD001272E0","Deployment"),("C27AD2F10987FCDD001272E0","Default"),
   ("C27AD2F70987FCDD001272E0","Development"),("C27AD2F80987FCDD001272E0","Deployment"),("C27AD2F90987FCDD001272E0","Default"))
HELPER=(("C27AD2F30987FCDD001272E0","Development"),("C27AD2F40987FCDD001272E0","Deployment"),("C27AD2F50987FCDD001272E0","Default"))
PC=(("C27AD2FB0987FCDD001272E0","Development"),("C27AD2FC0987FCDD001272E0","Deployment"),("C27AD2FD0987FCDD001272E0","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def b(s,i,n):
 x=s.index("\t\t"+i+" /* "+n+" */ = {"); return s[x:s.index("\n\t\t};",x)]
def blobs(t):
 o={}
 for l in g("ls-tree","-r",t).splitlines():
  m,p=l.split("\t",1); mode,k,sha=m.split()
  if k=="blob": o[p]=(mode,sha)
 return o
class UtilitiesPPC32(unittest.TestCase):
 def test_identity_and_review_boundary(self):
  self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB); self.assertEqual(g("rev-parse","HEAD:"+AR),AT)
  m=json.loads(M.read_text()); self.assertEqual(m["active_tree_sha"],AT); self.assertTrue(m["source_delta_review"]["material_architecture_sensitive_additions_found"]); self.assertFalse(m["source_delta_review"]["source_adaptation_required_for_ppc32"])
 def test_delta(self):
  r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
  for i,n in N:
   old=b(e,i,n); self.assertNotIn("ARCHS =",old); self.assertNotIn("VALID_ARCHS =",old)
   new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1).replace("\t\t\t\tPRODUCT_NAME = security_cdsa_utilities;","\t\t\t\tPRODUCT_NAME = security_cdsa_utilities;\n\t\t\t\tVALID_ARCHS = ppc;",1)
   e=e.replace(old,new,1)
  self.assertEqual(a,e); p="".join(difflib.unified_diff(r.splitlines(True),a.splitlines(True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P)); self.assertEqual(PATCH.read_text(),p)
 def test_boundaries(self):
  s=A.read_text(encoding="latin-1")
  for i,n in N:
   q=b(s,i,n); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1); self.assertNotIn("ppc64",q)
  for i,n in HELPER+PC:
   q=b(s,i,n); self.assertNotIn("ARCHS =",q); self.assertNotIn("VALID_ARCHS =",q)
 def test_project_only(self):
  a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
  for p in a:
   if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S")): self.assertEqual(a[p],r[p],p)
if __name__=="__main__": unittest.main()
