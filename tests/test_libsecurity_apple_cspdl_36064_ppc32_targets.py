"""Source-only guard for libsecurity_apple_cspdl-36064 PPC32 target selection."""
import difflib, json, subprocess, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libsecurity_apple_cspdl-36064"
RR="src/releases/10.6.8/libsecurity_apple_cspdl-36064"
PJ="libsecurity_apple_cspdl.xcodeproj/project.pbxproj"
A=ROOT/AR/PJ; R=ROOT/RR/PJ
PATCH=ROOT/"patches/libsecurity_apple_cspdl-36064-ppc32-targets.patch"
MANIFEST=ROOT/"patches/libsecurity_apple_cspdl-36064-ppc32-targets.json"
RT="5fa265636f76f88b605005fa09a768f0b0fe933e"
RB="34dec6aef6974c52ccef0226066f46ea56f52b9f"
AT="da077a914ed8f27affec8fc659ed7a923fe8656f"
NATIVE=(
("C27AD25D0987FCDC001272E0","Deployment"),("C27AD25E0987FCDC001272E0","normal from build folder"),
("C27AD25F0987FCDC001272E0","debug from build folder"),("C27AD2600987FCDC001272E0","profile from build folder"),
("C27AD2610987FCDC001272E0","all from build folder"),("C27AD2620987FCDC001272E0","Default"),
("C27AD2640987FCDC001272E0","Deployment"),("C27AD2650987FCDC001272E0","normal from build folder"),
("C27AD2660987FCDC001272E0","debug from build folder"),("C27AD2670987FCDC001272E0","profile from build folder"),
("C27AD2680987FCDC001272E0","all from build folder"),("C27AD2690987FCDC001272E0","Default"))
PROJECT=(("C27AD26B0987FCDC001272E0","Deployment"),("C27AD26C0987FCDC001272E0","normal from build folder"),
("C27AD26D0987FCDC001272E0","debug from build folder"),("C27AD26E0987FCDC001272E0","profile from build folder"),
("C27AD26F0987FCDC001272E0","all from build folder"),("C27AD2700987FCDC001272E0","Default"))

def go(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def block(s,i,n):
    m="\t\t"+i+" /* "+n+" */ = {"; st=s.index(m); return s[st:s.index("\n\t\t};",st)]
def blobs(t):
    out={}
    for line in go("ls-tree","-r",t).splitlines():
        meta,p=line.split("\t",1); mode,kind,sha=meta.split()
        if kind=="blob": out[p]=(mode,sha)
    return out

class CSPDLPPC32(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(go("rev-parse","HEAD:"+RR),RT)
        self.assertEqual(go("rev-parse","HEAD:"+RR+"/"+PJ),RB)
        self.assertEqual(go("rev-parse","HEAD:"+AR),AT)
        m=json.loads(MANIFEST.read_text())
        self.assertEqual(m["active_tree_sha"],AT)
    def test_exact_delta(self):
        r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
        for i,n in NATIVE:
            o=block(e,i,n); self.assertNotIn("ARCHS =",o); self.assertNotIn("VALID_ARCHS =",o)
            c=o.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1)
            c=c.replace("\t\t\t\tPRODUCT_NAME = security_apple_cspdl;","\t\t\t\tPRODUCT_NAME = security_apple_cspdl;\n\t\t\t\tVALID_ARCHS = ppc;",1)
            e=e.replace(o,c,1)
        self.assertEqual(a,e)
        d="".join(difflib.unified_diff(r.splitlines(True),a.splitlines(True),fromfile="a/"+AR+"/"+PJ,tofile="b/"+AR+"/"+PJ))
        self.assertEqual(PATCH.read_text(),d)
        self.assertEqual(len([x for x in d.splitlines() if x.startswith("+") and not x.startswith("+++")]),24)
    def test_boundaries(self):
        s=A.read_text(encoding="latin-1")
        for i,n in NATIVE:
            b=block(s,i,n); self.assertIn("\t\t\t\tARCHS = ppc;",b); self.assertIn("\t\t\t\tVALID_ARCHS = ppc;",b)
        for i,n in PROJECT:
            b=block(s,i,n); self.assertNotIn("ARCHS =",b); self.assertNotIn("VALID_ARCHS =",b)
    def test_only_project_blob_changes(self):
        a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r))
        self.assertEqual({p for p in a if a[p]!=r[p]},{PJ})
        for p in a:
            if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S")): self.assertEqual(a[p],r[p],p)

if __name__=="__main__": unittest.main()
