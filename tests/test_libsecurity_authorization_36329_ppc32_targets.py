"""Source-only guard for libsecurity_authorization-36329 PPC32 targets."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libsecurity_authorization-36329"; RR="src/releases/10.6.8/libsecurity_authorization-36329"; P="libsecurity_authorization.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P; PATCH=ROOT/"patches/libsecurity_authorization-36329-ppc32-targets.patch"; M=ROOT/"patches/libsecurity_authorization-36329-ppc32-targets.json"
RT="40f5fad125de2f87cc470f6106670bc3e7c6e8ae"; RB="f66e65dcca21345fbf1c7cd08e4289f4c2d9f9cd"; AT="a8297ae33f995513c8e722cab3703d10ea999f37"
N=(("C27AD2B00987FCDD001272E0","Development"),("C27AD2B10987FCDD001272E0","Deployment"),("C27AD2B20987FCDD001272E0","Default"),
   ("C27AD2B40987FCDD001272E0","Development"),("C27AD2B50987FCDD001272E0","Deployment"),("C27AD2B60987FCDD001272E0","Default"))
PC=(("C27AD2B80987FCDD001272E0","Development"),("C27AD2B90987FCDD001272E0","Deployment"),("C27AD2BA0987FCDD001272E0","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def b(s,i,n):
    x=s.index("\t\t"+i+" /* "+n+" */ = {"); return s[x:s.index("\n\t\t};",x)]
def blobs(t):
    o={}
    for l in g("ls-tree","-r",t).splitlines():
        m,p=l.split("\t",1); mode,k,sha=m.split()
        if k=="blob": o[p]=(mode,sha)
    return o
class AuthorizationPPC32(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB); self.assertEqual(g("rev-parse","HEAD:"+AR),AT)
        m=json.loads(M.read_text()); self.assertEqual(m["active_tree_sha"],AT); self.assertFalse(m["source_delta_review"]["material_architecture_sensitive_additions_found"])
    def test_delta(self):
        r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
        for i,n in N:
            old=b(e,i,n); self.assertNotIn("ARCHS =",old); self.assertNotIn("VALID_ARCHS =",old)
            new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1)
            new=new.replace("\t\t\t\tPRODUCT_NAME = security_authorization;","\t\t\t\tPRODUCT_NAME = security_authorization;\n\t\t\t\tVALID_ARCHS = ppc;",1)
            e=e.replace(old,new,1)
        self.assertEqual(a,e)
        p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P))
        self.assertEqual(PATCH.read_text(),p); self.assertEqual(len([x for x in p.splitlines() if x.startswith("+") and not x.startswith("+++")]),12)
    def test_boundaries(self):
        s=A.read_text(encoding="latin-1")
        for i,n in N:
            q=b(s,i,n); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
        for i,n in PC:
            q=b(s,i,n); self.assertNotIn("ARCHS =",q); self.assertNotIn("VALID_ARCHS =",q)
    def test_project_only(self):
        a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
        for p in a:
            if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S")): self.assertEqual(a[p],r[p],p)
if __name__=="__main__": unittest.main()
