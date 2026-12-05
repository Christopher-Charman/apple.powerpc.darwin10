"""Source-only guard for libsecurity_apple_file_dl-36064 PPC32 target selection."""
import difflib, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libsecurity_apple_file_dl-36064"; RR="src/releases/10.6.8/libsecurity_apple_file_dl-36064"
PJ="libsecurity_apple_file_dl.xcodeproj/project.pbxproj"
A=ROOT/AR/PJ; R=ROOT/RR/PJ; PATCH=ROOT/"patches/libsecurity_apple_file_dl-36064-ppc32-targets.patch"
RT="298dbd2f7521ee03c283c858413c9f12bc00be35"; RB="42700b8622a7c3f531afb8b360b93c2d17a360d3"; AT="9ae6f74d1b7d7cb4075f1b6f3325e8a5b7c07197"
N=(("C27AD2740987FCDC001272E0","Development"),("C27AD2750987FCDC001272E0","Deployment"),("C27AD2760987FCDC001272E0","Default"),
   ("C27AD2780987FCDC001272E0","Development"),("C27AD2790987FCDC001272E0","Deployment"),("C27AD27A0987FCDC001272E0","Default"))
P=(("C27AD27C0987FCDC001272E0","Development"),("C27AD27D0987FCDC001272E0","Deployment"),("C27AD27E0987FCDC001272E0","Default"))
def go(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def block(s,i,n):
    m="\t\t"+i+" /* "+n+" */ = {"; st=s.index(m); return s[st:s.index("\n\t\t};",st)]
def blobs(t):
    o={}
    for line in go("ls-tree","-r",t).splitlines():
        meta,p=line.split("\t",1); mode,kind,sha=meta.split()
        if kind=="blob": o[p]=(mode,sha)
    return o
class FileDLPPC32(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(go("rev-parse","HEAD:"+RR),RT); self.assertEqual(go("rev-parse","HEAD:"+RR+"/"+PJ),RB); self.assertEqual(go("rev-parse","HEAD:"+AR),AT)
    def test_exact_delta(self):
        r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
        for i,n in N:
            o=block(e,i,n); self.assertNotIn("ARCHS =",o); self.assertNotIn("VALID_ARCHS =",o)
            c=o.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1)
            c=c.replace("\t\t\t\tPRODUCT_NAME = security_apple_file_dl;","\t\t\t\tPRODUCT_NAME = security_apple_file_dl;\n\t\t\t\tVALID_ARCHS = ppc;",1)
            e=e.replace(o,c,1)
        self.assertEqual(a,e)
        d="".join(difflib.unified_diff(r.splitlines(True),a.splitlines(True),fromfile="a/"+AR+"/"+PJ,tofile="b/"+AR+"/"+PJ))
        self.assertEqual(PATCH.read_text(),d); self.assertEqual(len([x for x in d.splitlines() if x.startswith("+") and not x.startswith("+++")]),12)
    def test_boundaries(self):
        s=A.read_text(encoding="latin-1")
        for i,n in N:
            b=block(s,i,n); self.assertIn("\t\t\t\tARCHS = ppc;",b); self.assertIn("\t\t\t\tVALID_ARCHS = ppc;",b)
        for i,n in P:
            b=block(s,i,n); self.assertNotIn("ARCHS =",b); self.assertNotIn("VALID_ARCHS =",b)
    def test_only_project_blob_changes(self):
        a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{PJ})
        for p in a:
            if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S")): self.assertEqual(a[p],r[p],p)
if __name__=="__main__": unittest.main()
