"""Source-only guard for security_dotmac_tp-38498 PPC32 bundle."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/security_dotmac_tp-38498"; RR="src/releases/10.6.8/security_dotmac_tp-38498"
P="security_dotmac_tp.xcodeproj/project.pbxproj"; A=ROOT/AR/P; R=ROOT/RR/P
PATCH=ROOT/"patches/security_dotmac_tp-38498-ppc32-target.patch"; M=ROOT/"patches/security_dotmac_tp-38498-ppc32-target.json"
RT="821d0a02fb279b0767202cebb3764587f0b04472"; RB="b1ac4e88b146880cdbdb9f450f55550b583f7f4a"
AT="3707f8d09c3e263fffe65db84739de908ebe1053"; AB="0c34f4b9d372c863e9aa8a19cb36b21c76a15193"
N=(("C27AD4660987FCE9001272E0","Development"),("C27AD4670987FCE9001272E0","Deployment"),("C27AD4680987FCE9001272E0","Default"))
FRAME=(("C27AD46A0987FCE9001272E0","Development"),("C27AD46B0987FCE9001272E0","Deployment"),("C27AD46C0987FCE9001272E0","Default"))
AGG=(("C27AD46E0987FCE9001272E0","Development"),("C27AD46F0987FCE9001272E0","Deployment"),("C27AD4700987FCE9001272E0","Default"))
PROJ=(("C27AD4720987FCE9001272E0","Development"),("C27AD4730987FCE9001272E0","Deployment"),("C27AD4740987FCE9001272E0","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def block(s,i,n):
 x=s.index("\t\t"+i+" /* "+n+" */ = {"); return s[x:s.index("\n\t\t};",x)]
def blobs(t):
 o={}
 for line in g("ls-tree","-r",t).splitlines():
  meta,p=line.split("\t",1); mode,k,sha=meta.split()
  if k=="blob": o[p]=(mode,sha)
 return o
class DotMacTPPPC32(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB)
  self.assertEqual(g("rev-parse","HEAD:"+AR),AT); self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+P),AB)
 def test_exact_delta(self):
  r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
  for ident,name in N:
   old=block(e,ident,name); self.assertNotIn("ARCHS =",old); self.assertNotIn("VALID_ARCHS =",old)
   new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n\t\t\t\tVALID_ARCHS = ppc;\n",1)
   e=e.replace(old,new,1)
  self.assertEqual(a,e)
  p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P))
  self.assertEqual(PATCH.read_text(),p); self.assertEqual(len([x for x in p.splitlines() if x.startswith("+") and not x.startswith("+++")]),6)
 def test_selective_target_boundary(self):
  s=A.read_text(encoding="latin-1")
  for ident,name in N:
   q=block(s,ident,name); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
  for group in (FRAME,AGG,PROJ):
   for ident,name in group:
    q=block(s,ident,name); self.assertNotIn("ARCHS =",q); self.assertNotIn("VALID_ARCHS =",q)
  project=A.read_text(encoding="latin-1")
  framework=project[project.index("05B8665306C0211B005E1549 /* security_dotmac_tp */ = {"):project.index("\n\t\t};",project.index("05B8665306C0211B005E1549 /* security_dotmac_tp */ = {"))]
  self.assertIn("Headers",framework); self.assertNotIn("Sources",framework); self.assertNotIn("Frameworks",framework)
 def test_project_only_mutation(self):
  a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
  for p in a:
   if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S")): self.assertEqual(a[p],r[p],p)
 def test_snow_digest_delta_preserved(self):
  p="lib/dotMacXmlRpc.cpp"; self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),"ccdabb480e1d9bfd79f5b962950d598fe46122b8")
  s=(ROOT/AR/p).read_text(encoding="latin-1"); self.assertIn("kCFHTTPAuthenticationSchemeDigest",s)
  m=json.loads(M.read_text()); self.assertFalse(m["source_delta_review"]["material_architecture_sensitive_additions_found"])
 def test_manifest(self):
  m=json.loads(M.read_text()); self.assertEqual(m["mutation"],"project-build-settings-only"); self.assertEqual(m["active_tree_sha"],AT)
  self.assertTrue(m["accepted_target"]["source_bearing"]); self.assertFalse(m["excluded_native_target"]["source_bearing"])
  self.assertEqual(m["accepted_target"]["archs"],["ppc"]); self.assertFalse(m["project_configuration_boundary"]["changed"])
  self.assertEqual(m["leopard_tag"],"security_dotmac_tp-33607")
if __name__=="__main__": unittest.main()
