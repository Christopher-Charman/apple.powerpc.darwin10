"""Source-only guard for securityd-40600 PPC32 daemon target."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/securityd-40600"; RR="src/releases/10.6.8/securityd-40600"
P="securityd.xcodeproj/project.pbxproj"; A=ROOT/AR/P; R=ROOT/RR/P
PATCH=ROOT/"patches/securityd-40600-ppc32-target.patch"; M=ROOT/"patches/securityd-40600-ppc32-target.json"
RT="6c708bd3a67ad6ebcb37ddbbdb7d2c992a442e34"; RB="c27df0a68e049cd0976c092721cb3a9953ed762c"
AT="3ccad2ed32454d3a72bfa321347e5125c03bd159"; AB="2c405a789924ba0d527daa5e47c4c81ba6563b42"
CONFIGS=(("AA6D4B8C0E6F3BB80050206D","Development"),("AA6D4B8D0E6F3BB80050206D","Deployment"),("AA6D4B8E0E6F3BB80050206D","normal with debug"),("AA6D4B8F0E6F3BB80050206D","Default"))
PROJECT=(("C27AD4AE0987FCF4001272E0","Development"),("C27AD4AF0987FCF4001272E0","Deployment"),("C27AD4B00987FCF4001272E0","normal with debug"),("C27AD4B10987FCF4001272E0","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def block(s,i,n):
 x=s.index("\t\t"+i+" /* "+n+" */ = {"); return s[x:s.index("\n\t\t};",x)]
def blobs(t):
 o={}
 for line in g("ls-tree","-r",t).splitlines():
  meta,p=line.split("\t",1); mode,k,sha=meta.split()
  if k=="blob": o[p]=(mode,sha)
 return o
class SecuritydPPC32(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB)
  self.assertEqual(g("rev-parse","HEAD:"+AR),AT); self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+P),AB)
 def test_exact_delta_and_patch(self):
  r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
  for ident,name in CONFIGS:
   old=block(e,ident,name)
   if name=="Development":
    self.assertIn('ARCHS = "$(NATIVE_ARCH)";',old)
    new=old.replace('ARCHS = "$(NATIVE_ARCH)";','ARCHS = ppc;\n\t\t\t\tVALID_ARCHS = ppc;')
   else:
    self.assertNotIn("ARCHS =",old); self.assertNotIn("VALID_ARCHS =",old)
    new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n\t\t\t\tVALID_ARCHS = ppc;\n",1)
   e=e.replace(old,new,1)
  self.assertEqual(a,e)
  p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P))
  self.assertEqual(PATCH.read_text(),p)
  self.assertEqual(len([x for x in p.splitlines() if x.startswith("+") and not x.startswith("+++")]),8)
  self.assertEqual(len([x for x in p.splitlines() if x.startswith("-") and not x.startswith("---")]),1)
 def test_native_target_selects_ppc(self):
  s=A.read_text(encoding="latin-1")
  for ident,name in CONFIGS:
   q=block(s,ident,name); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
  start=s.index("AA6D4B890E6F3BB80050206D /* securityd */ = {"); q=s[start:s.index("\n\t\t};",start)]
  self.assertIn("Sources",q); self.assertIn("Frameworks",q); self.assertIn('productType = "com.apple.product-type.tool";',q)
 def test_project_policy_remains_pristine(self):
  a=A.read_text(encoding="latin-1"); r=R.read_text(encoding="latin-1")
  for ident,name in PROJECT: self.assertEqual(block(a,ident,name),block(r,ident,name))
 def test_only_project_blob_changes(self):
  a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
  for p in a:
   if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S",".d")): self.assertEqual(a[p],r[p],p)
 def test_source_representation_is_powerpc_safe_by_policy(self):
  files=[p for p in (ROOT/AR/"src").iterdir() if p.is_file()]
  source="\n".join(p.read_text(encoding="latin-1",errors="ignore") for p in files)
  for needle in ("__i386__","__x86_64__","__ppc__","__ppc64__"): self.assertNotIn(needle,source)
  for marker in ("ssize_t bytesWritten","CFIndex numItems","audit_token_t","mach_port_t"): self.assertIn(marker,source)
  shared=(ROOT/AR/"src/SharedMemoryServer.cpp").read_text(encoding="latin-1")
  self.assertIn("OSSwapHostToBigInt32",shared); self.assertIn("OSSwapBigToHostInt32",shared)
 def test_manifest(self):
  m=json.loads(M.read_text()); self.assertEqual(m["mutation"],"native-target-build-settings-only"); self.assertEqual(m["active_tree_sha"],AT)
  self.assertTrue(m["source_delta_review"]["explicit_endian_conversion"]); self.assertFalse(m["source_delta_review"]["cpu_family_source_selector_found"])
  self.assertFalse(m["project_configuration_boundary"]["changed"]); self.assertEqual(m["accepted_target"]["archs"],["ppc"])
if __name__=="__main__": unittest.main()
