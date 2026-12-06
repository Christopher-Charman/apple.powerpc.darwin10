"""Source-only guard for libsecurity_cms-36064 PPC32 targets."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libsecurity_cms-36064"; RR="src/releases/10.6.8/libsecurity_cms-36064"; P="libsecurity_cms.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P; PATCH=ROOT/"patches/libsecurity_cms-36064-ppc32-targets.patch"; M=ROOT/"patches/libsecurity_cms-36064-ppc32-targets.json"
RT="51f9babd877883c1935ee7824155ec4ee27636a5"; RB="ebc6fe4f7b46ca11dab195d08822c99376a2811d"; AT="10dc2157968fcde1fcc874ed56b33da94f175779"
N=(("C263E67209A2971B000043F1","Development"),("C263E67309A2971B000043F1","Deployment"),("C263E67409A2971B000043F1","Default"),
   ("C263E67609A2971B000043F1","Development"),("C263E67709A2971B000043F1","Deployment"),("C263E67809A2971B000043F1","Default"))
PC=(("C263E67A09A2971B000043F1","Development"),("C263E67B09A2971B000043F1","Deployment"),("C263E67C09A2971B000043F1","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def b(s,i,n):
 x=s.index("\t\t"+i+" /* "+n+" */ = {"); return s[x:s.index("\n\t\t};",x)]
def blobs(t):
 o={}
 for l in g("ls-tree","-r",t).splitlines():
  m,p=l.split("\t",1); mode,k,sha=m.split()
  if k=="blob": o[p]=(mode,sha)
 return o
class CMSPPC32(unittest.TestCase):
 def test_identity_and_source_review(self):
  self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB); self.assertEqual(g("rev-parse","HEAD:"+AR),AT)
  m=json.loads(M.read_text(encoding="utf-8")); self.assertEqual(m["active_tree_sha"],AT); self.assertFalse(m["source_delta_review"]["material_architecture_sensitive_additions_found"])
 def test_exact_delta(self):
  r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
  for i,n in N:
   old=b(e,i,n); self.assertNotIn("ARCHS =",old); self.assertNotIn("VALID_ARCHS =",old)
   new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1)
   new=new.replace("\t\t\t\tPRODUCT_NAME = security_cms;","\t\t\t\tPRODUCT_NAME = security_cms;\n\t\t\t\tVALID_ARCHS = ppc;",1)
   e=e.replace(old,new,1)
  self.assertEqual(a,e)
  p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P))
  self.assertEqual(PATCH.read_text(encoding="utf-8"),p); self.assertEqual(len([x for x in p.splitlines() if x.startswith("+") and not x.startswith("+++")]),12)
 def test_boundaries(self):
  s=A.read_text(encoding="latin-1")
  for i,n in N:
   q=b(s,i,n); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
  for i,n in PC:
   q=b(s,i,n); self.assertNotIn("ARCHS =",q); self.assertNotIn("VALID_ARCHS =",q)
 def test_only_project_blob_changes(self):
  a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
  for p in a:
   if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S")): self.assertEqual(a[p],r[p],p)
if __name__=="__main__": unittest.main()
