"""Source-only guard for security_ocspd-55005 PPC32 native target."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/security_ocspd-55005"; RR="src/releases/10.6.8/security_ocspd-55005"
P="security_ocspd.xcodeproj/project.pbxproj"; A=ROOT/AR/P; R=ROOT/RR/P
PATCH=ROOT/"patches/security_ocspd-55005-ppc32-target.patch"; M=ROOT/"patches/security_ocspd-55005-ppc32-target.json"
RT="0602bb8a84bf4ffac9ae6506d0d6509be9f93f7e"; RB="05e32d65a5a3d2f7969f2bf6cc9dd3d153433972"
AT="81443d456fda3dc68ba1098c21d041a9bb0b4d0e"; AB="03909179cda156cea5168b101b788ea00ea18f77"
N=(("C27AD4780987FCE9001272E0","Development"),("C27AD4790987FCE9001272E0","Deployment"),("C27AD47A0987FCE9001272E0","Default"))
PROJ=(("C27AD4800987FCE9001272E0","Development"),("C27AD4810987FCE9001272E0","Deployment"),("C27AD4820987FCE9001272E0","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def block(s,i,n):
 x=s.index("\t\t"+i+" /* "+n+" */ = {"); return s[x:s.index("\n\t\t};",x)]
def blobs(t):
 o={}
 for line in g("ls-tree","-r",t).splitlines():
  meta,p=line.split("\t",1); mode,k,sha=meta.split()
  if k=="blob": o[p]=(mode,sha)
 return o
class SecurityOCSPDPPC32(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB)
  self.assertEqual(g("rev-parse","HEAD:"+AR),AT); self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+P),AB)
 def test_exact_release_delta(self):
  r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
  for ident,name in N:
   old=block(e,ident,name); self.assertNotIn("ARCHS =",old); self.assertNotIn("VALID_ARCHS =",old)
   new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n\t\t\t\tVALID_ARCHS = ppc;\n",1)
   e=e.replace(old,new,1)
  self.assertEqual(a,e)
  p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P))
  self.assertEqual(PATCH.read_text(),p)
  self.assertEqual(len([x for x in p.splitlines() if x.startswith("+") and not x.startswith("+++")]),6)
 def test_native_target_and_project_boundary(self):
  a=A.read_text(encoding="latin-1"); r=R.read_text(encoding="latin-1")
  for ident,name in N:
   q=block(a,ident,name); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
  for ident,name in PROJ:
   self.assertEqual(block(a,ident,name),block(r,ident,name))
  self.assertIn('ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";',block(a,"C27AD4810987FCE9001272E0","Deployment"))
  target=a[a.index("051BDB7E069B379F00F9D07E /* ocspd */ = {"):a.index("\n\t\t};",a.index("051BDB7E069B379F00F9D07E /* ocspd */ = {"))]
  self.assertIn("Sources",target); self.assertIn("Frameworks",target); self.assertIn('productType = "com.apple.product-type.tool";',target)
 def test_project_only_mutation(self):
  a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
  for p in a:
   if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S")): self.assertEqual(a[p],r[p],p)
 def test_snow_source_native_width_and_no_cpu_fork(self):
  n=(ROOT/AR/"server/ocspdNetwork.cpp").read_text(encoding="latin-1")
  for marker in ("CFIndex increment","size_t responseLength","size_t previousLength","CFIndex bytesRead"): self.assertIn(marker,n)
  files=list((ROOT/AR/"server").glob("*.cpp"))+list((ROOT/AR/"server").glob("*.h"))
  source="\n".join(p.read_text(encoding="latin-1") for p in files)
  for needle in ("__i386__","__x86_64__","__ppc__","__ppc64__"): self.assertNotIn(needle,source)
 def test_manifest_and_supersession(self):
  m=json.loads(M.read_text()); self.assertEqual(m["mutation"],"native-target-build-settings-only"); self.assertEqual(m["active_tree_sha"],AT)
  self.assertEqual(m["supersedes"]["pull_request"],114); self.assertFalse(m["project_configuration_boundary"]["changed"])
  self.assertEqual(m["accepted_target"]["archs"],["ppc"]); self.assertFalse(m["source_delta_review"]["material_architecture_sensitive_additions_found"])
if __name__=="__main__": unittest.main()
