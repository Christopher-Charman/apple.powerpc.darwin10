"""Source-only guard for security_systemkeychain-39457 PPC32 tools."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/security_systemkeychain-39457"; RR="src/releases/10.6.8/security_systemkeychain-39457"
P="security_systemkeychain.xcodeproj/project.pbxproj"; A=ROOT/AR/P; R=ROOT/RR/P
PATCH=ROOT/"patches/security_systemkeychain-39457-ppc32-targets.patch"; M=ROOT/"patches/security_systemkeychain-39457-ppc32-targets.json"
RT="a2038a686d0d1529957c44e8b72fb02adec0df89"; RB="d6cf9383683145c8670fcc9dcb0e0caeb4fcdb94"
AT="bc0c2c50ab855d067d03d14e235ff308060ccd02"; AB="fc396185368a52ea41ca2aa7c5175bd8e7d9f03b"
CONFIGS=(
 ("52558D360B274C4500CD7E39","Development"),("52558D370B274C4500CD7E39","Deployment"),("52558D380B274C4500CD7E39","Default"),
 ("C21CFB710A24CBEC006CD5B1","Development"),("C21CFB720A24CBEC006CD5B1","Deployment"),("C21CFB730A24CBEC006CD5B1","Default"),
 ("C27AD4900987FCEF001272E0","Development"),("C27AD4910987FCEF001272E0","Deployment"),("C27AD4920987FCEF001272E0","Default"),
 ("C297EE5D0AAE898800084FFC","Development"),("C297EE5E0AAE898800084FFC","Deployment"),("C297EE5F0AAE898800084FFC","Default"))
PROJECT=(("C27AD4940987FCEF001272E0","Development"),("C27AD4950987FCEF001272E0","Deployment"),("C27AD4960987FCEF001272E0","Default"))
TARGETS=("4CA1FEB5052A3C6D00F22E42","52558D310B274C4400CD7E39","C21CFB690A24CBDB006CD5B1","C297EE4E0AAE898700084FFC")
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def block(s,i,n):
 x=s.index("\t\t"+i+" /* "+n+" */ = {"); return s[x:s.index("\n\t\t};",x)]
def blobs(t):
 o={}
 for line in g("ls-tree","-r",t).splitlines():
  meta,p=line.split("\t",1); mode,k,sha=meta.split()
  if k=="blob": o[p]=(mode,sha)
 return o
class SystemKeychainPPC32(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB)
  self.assertEqual(g("rev-parse","HEAD:"+AR),AT); self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+P),AB)
 def test_exact_delta_and_patch(self):
  r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
  for ident,name in CONFIGS:
   old=block(e,ident,name); self.assertNotIn("ARCHS =",old); self.assertNotIn("VALID_ARCHS =",old)
   new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n\t\t\t\tVALID_ARCHS = ppc;\n",1)
   e=e.replace(old,new,1)
  self.assertEqual(a,e)
  p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P))
  self.assertEqual(PATCH.read_text(),p)
  self.assertEqual(len([x for x in p.splitlines() if x.startswith("+") and not x.startswith("+++")]),24)
 def test_all_native_tool_configs_select_ppc(self):
  s=A.read_text(encoding="latin-1")
  for ident,name in CONFIGS:
   q=block(s,ident,name); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
  for target in TARGETS:
   start=s.index(target+" /*"); end=s.index("\n\t\t};",start); q=s[start:end]
   self.assertIn("Sources",q); self.assertIn('productType = "com.apple.product-type.tool";',q)
 def test_project_and_aggregate_policy_remain_pristine(self):
  a=A.read_text(encoding="latin-1"); r=R.read_text(encoding="latin-1")
  for ident,name in PROJECT: self.assertEqual(block(a,ident,name),block(r,ident,name))
  for ident,name in (("C21CFB750A24CBEC006CD5B1","Development"),("C21CFB760A24CBEC006CD5B1","Deployment"),("C21CFB770A24CBEC006CD5B1","Default")):
   self.assertEqual(block(a,ident,name),block(r,ident,name))
 def test_only_project_blob_changes(self):
  a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
  for p in a:
   if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S",".sh")): self.assertEqual(a[p],r[p],p)
 def test_final_source_has_no_cpu_family_fork(self):
  files=list((ROOT/AR/"src").glob("*"))
  source="\n".join(p.read_text(encoding="latin-1",errors="ignore") for p in files if p.is_file())
  for needle in ("__i386__","__x86_64__","__ppc__","__ppc64__"): self.assertNotIn(needle,source)
 def test_manifest(self):
  m=json.loads(M.read_text()); self.assertEqual(m["mutation"],"native-target-build-settings-only"); self.assertEqual(m["active_tree_sha"],AT)
  self.assertFalse(m["source_delta_review"]["material_architecture_sensitive_additions_found"])
  self.assertFalse(m["project_configuration_boundary"]["changed"]); self.assertEqual(m["archs"],["ppc"])
if __name__=="__main__": unittest.main()
