"""Source-only guard for security_crlrefresh-36090 PPC32 target."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/security_crlrefresh-36090"; RR="src/releases/10.6.8/security_crlrefresh-36090"
P="security_crlrefresh.xcodeproj/project.pbxproj"; A=ROOT/AR/P; R=ROOT/RR/P
PATCH=ROOT/"patches/security_crlrefresh-36090-ppc32-target.patch"; M=ROOT/"patches/security_crlrefresh-36090-ppc32-target.json"
RT="8a3915a821179a91b107805ad0399bd92de1f362"; RB="f5d2817a68519bdcf90f6b931c302bbf81a8b292"
AT="482a84fafda5e0741fd97b51ae95fe22aeb52543"; AB="02795b9004f26a444bc590cd14655c0e56a16187"; SRC="ca3ea209d50a2008bccb8fc9ccb76f9f6c3a6aff"
N=(("C27AD45C0987FCE9001272E0","Development"),("C27AD45D0987FCE9001272E0","Deployment"),("C27AD45E0987FCE9001272E0","Default"))
PC=(("C27AD4600987FCE9001272E0","Development"),("C27AD4610987FCE9001272E0","Deployment"),("C27AD4620987FCE9001272E0","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def block(s,i,n):
 x=s.index("\t\t"+i+" /* "+n+" */ = {"); return s[x:s.index("\n\t\t};",x)]
def blobs(t):
 o={}
 for line in g("ls-tree","-r",t).splitlines():
  meta,p=line.split("\t",1); mode,k,sha=meta.split()
  if k=="blob": o[p]=(mode,sha)
 return o
class CRLRefreshPPC32(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB)
  self.assertEqual(g("rev-parse","HEAD:"+AR),AT); self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+P),AB)
  self.assertEqual(g("rev-parse","HEAD:"+AR+"/src/crlRefresh.cpp"),SRC)
 def test_exact_delta(self):
  r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
  for ident,name in N:
   old=block(e,ident,name); self.assertNotIn("ARCHS =",old); self.assertNotIn("VALID_ARCHS =",old)
   new=old.replace("\t\t\t\tCURRENT_PROJECT_VERSION = 36090;","\t\t\t\tARCHS = ppc;\n\t\t\t\tCURRENT_PROJECT_VERSION = 36090;",1)
   new=new.replace('\t\t\t\tVERSIONING_SYSTEM = "apple-generic";','\t\t\t\tVALID_ARCHS = ppc;\n\t\t\t\tVERSIONING_SYSTEM = "apple-generic";',1)
   e=e.replace(old,new,1)
  self.assertEqual(a,e)
  p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P))
  self.assertEqual(PATCH.read_text(),p); self.assertEqual(len([x for x in p.splitlines() if x.startswith("+") and not x.startswith("+++")]),6)
 def test_boundaries(self):
  s=A.read_text(encoding="latin-1")
  for ident,name in N:
   q=block(s,ident,name); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
  for ident,name in PC:
   q=block(s,ident,name); self.assertNotIn("ARCHS =",q); self.assertNotIn("VALID_ARCHS =",q)
 def test_project_only_and_predecessor_source_identity(self):
  a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
  for p in a:
   if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S")): self.assertEqual(a[p],r[p],p)
  m=json.loads(M.read_text()); self.assertEqual(m["source_delta_review"]["predecessor_source_blob_sha"],SRC); self.assertEqual(m["source_delta_review"]["snow_source_blob_sha"],SRC)
 def test_manifest(self):
  m=json.loads(M.read_text()); self.assertEqual(m["mutation"],"project-build-settings-only"); self.assertEqual(m["active_tree_sha"],AT)
  self.assertEqual(m["accepted_target"]["archs"],["ppc"]); self.assertFalse(m["project_configuration_boundary"]["changed"])
  self.assertFalse(m["source_delta_review"]["material_architecture_sensitive_additions_found"])
if __name__=="__main__": unittest.main()
