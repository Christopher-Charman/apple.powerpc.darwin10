"""Source-only guard for libsecurity_codesigning-55005 selective PPC32 targets."""
import difflib, json, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libsecurity_codesigning-55005"; RR="src/releases/10.6.8/libsecurity_codesigning-55005"; P="libsecurity_codesigning.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P
PATCH=ROOT/"patches/libsecurity_codesigning-55005-ppc32-source-targets.patch"; M=ROOT/"patches/libsecurity_codesigning-55005-ppc32-source-targets.json"
RT="64c0de7cb7e940199b1529ab1b3a98aa250cdf06"; RB="951bd003eb157d9712f4dd01882a4493819fe3d6"; AT="59712e91bae002337dd7ce3e82269590e8573f1e"
N=(("C263E67609A2971B000043F1","Development","security_codesigning"),("C263E67709A2971B000043F1","Deployment","security_codesigning"),("C263E67809A2971B000043F1","Default","security_codesigning"),
   ("C2BC1F280B580D3F003EC9DC","Development","integrity"),("C2BC1F290B580D3F003EC9DC","Deployment","integrity"),("C2BC1F2A0B580D3F003EC9DC","Default","integrity"),
   ("C2BC1F310B580D69003EC9DC","Development","codehost"),("C2BC1F320B580D69003EC9DC","Deployment","codehost"),("C2BC1F330B580D69003EC9DC","Default","codehost"))
E=(("C263E67209A2971B000043F1","Development"),("C263E67309A2971B000043F1","Deployment"),("C263E67409A2971B000043F1","Default"),
   ("C263E67A09A2971B000043F1","Development"),("C263E67B09A2971B000043F1","Deployment"),("C263E67C09A2971B000043F1","Default"),
   ("C26AC70A0DAEB3A8005BFB40","Development"),("C26AC70B0DAEB3A8005BFB40","Deployment"),("C26AC70C0DAEB3A8005BFB40","Default"),
   ("C2D383C10A23A8E3005C63A2","Development"),("C2D383C20A23A8E3005C63A2","Deployment"),("C2D383C30A23A8E3005C63A2","Default"),
   ("C2E287480B5D8FD8009336A0","Development"),("C2E287490B5D8FD8009336A0","Deployment"),("C2E2874A0B5D8FD8009336A0","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def block(s,i,n):
    x=s.index("\t\t"+i+" /* "+n+" */ = {"); return s[x:s.index("\n\t\t};",x)]
def blobs(t):
    out={}
    for line in g("ls-tree","-r",t).splitlines():
        meta,path=line.split("\t",1); mode,kind,sha=meta.split()
        if kind=="blob": out[path]=(mode,sha)
    return out
class CodeSigningPPC32(unittest.TestCase):
    def test_identity_and_review_record(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB); self.assertEqual(g("rev-parse","HEAD:"+AR),AT)
        self.assertEqual(g("rev-parse","HEAD:"+RR+"/lib/machorep.cpp"),"1aaa608c4c72549e5f0b05a5340d70489745c723")
        m=json.loads(M.read_text(encoding="utf-8")); self.assertEqual(m["active_tree_sha"],AT); self.assertTrue(m["source_delta_review"]["architecture_neutral"])
    def test_exact_selective_delta(self):
        r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); expected=r
        for i,n,product in N:
            old=block(expected,i,n); self.assertNotIn("\n\t\t\t\tARCHS =",old); self.assertNotIn("\n\t\t\t\tVALID_ARCHS =",old)
            new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1)
            marker="\t\t\t\tPRODUCT_NAME = "+product+";"; self.assertIn(marker,new)
            new=new.replace(marker,marker+"\n\t\t\t\tVALID_ARCHS = ppc;",1); expected=expected.replace(old,new,1)
        self.assertEqual(a,expected)
        p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P))
        self.assertEqual(PATCH.read_text(encoding="utf-8"),p); self.assertEqual(len([x for x in p.splitlines() if x.startswith("+") and not x.startswith("+++ ")]),18)
    def test_excluded_boundaries_remain_arch_neutral(self):
        s=A.read_text(encoding="latin-1")
        for i,n in E:
            q=block(s,i,n); self.assertNotIn("\n\t\t\t\tARCHS =",q); self.assertNotIn("\n\t\t\t\tVALID_ARCHS =",q)
    def test_only_project_blob_changes(self):
        a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
        for p in a:
            if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S")): self.assertEqual(a[p],r[p],p)
    def test_upstream_machorep_delta_is_preserved(self):
        s=(ROOT/AR/"lib/machorep.cpp").read_text(encoding="latin-1")
        self.assertIn("s += it->displayName();",s); self.assertIn('archs.begin()->displayName()',s)
if __name__=="__main__": unittest.main()
