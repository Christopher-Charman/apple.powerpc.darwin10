"""Source-only guard for libsecurity_cdsa_utils-36064 PPC32 targets."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libsecurity_cdsa_utils-36064"; RR="src/releases/10.6.8/libsecurity_cdsa_utils-36064"; P="libsecurity_cdsa_utils.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P; PATCH=ROOT/"patches/libsecurity_cdsa_utils-36064-ppc32-targets.patch"; M=ROOT/"patches/libsecurity_cdsa_utils-36064-ppc32-targets.json"
RT="9d02fdcd38794737a8e77391a871cae3b0ab2cfc"; RB="c4654ec6527a8573d70c4ead02746d35e7b1b412"; AT="fea237d6db90a3ed6bc2c62a2f250435dbf6ab29"
N=(("C27AD3010987FCDE001272E0","Development"),("C27AD3020987FCDE001272E0","Deployment"),("C27AD3030987FCDE001272E0","Default"),
   ("C27AD3050987FCDE001272E0","Development"),("C27AD3060987FCDE001272E0","Deployment"),("C27AD3070987FCDE001272E0","Default"))
PC=(("C27AD3090987FCDE001272E0","Development"),("C27AD30A0987FCDE001272E0","Deployment"),("C27AD30B0987FCDE001272E0","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def b(s,i,n):
 x=s.index("\t\t"+i+" /* "+n+" */ = {"); return s[x:s.index("\n\t\t};",x)]
def blobs(t):
 o={}
 for l in g("ls-tree","-r",t).splitlines():
  m,p=l.split("\t",1); mode,k,sha=m.split()
  if k=="blob": o[p]=(mode,sha)
 return o
class CDSAUtilsPPC32(unittest.TestCase):
 def test_identity_and_source_review(self):
  self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB); self.assertEqual(g("rev-parse","HEAD:"+AR),AT)
  m=json.loads(M.read_text(encoding="utf-8")); self.assertEqual(m["active_tree_sha"],AT); self.assertFalse(m["source_delta_review"]["material_architecture_sensitive_additions_found"])
 def test_exact_delta(self):
  r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
  for i,n in N:
   old=b(e,i,n); self.assertNotIn("ARCHS =",old); self.assertNotIn("VALID_ARCHS =",old)
   new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1)
   new=new.replace("\t\t\t\tPRODUCT_NAME = security_cdsa_utils;","\t\t\t\tPRODUCT_NAME = security_cdsa_utils;\n\t\t\t\tVALID_ARCHS = ppc;",1)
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
