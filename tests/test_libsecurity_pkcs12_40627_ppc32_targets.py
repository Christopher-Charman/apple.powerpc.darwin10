"""Source-only guard for libsecurity_pkcs12-40627 PPC32 target selection."""

import difflib, json, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ACTIVE_ROOT="src/powerpc/libsecurity_pkcs12-40627"; RELEASE_ROOT="src/releases/10.6.8/libsecurity_pkcs12-40627"
PROJECT="libsecurity_pkcs12.xcodeproj/project.pbxproj"
ACTIVE=ROOT/ACTIVE_ROOT/PROJECT; RELEASE=ROOT/RELEASE_ROOT/PROJECT
PATCH=ROOT/"patches/libsecurity_pkcs12-40627-ppc32-targets.patch"; MANIFEST=ROOT/"patches/libsecurity_pkcs12-40627-ppc32-targets.json"
RELEASE_TREE="2a3e01de8c513a6116819bde2e56fdbc52a31084"; RELEASE_PROJECT_BLOB="a1c3106fd5f95b942c5c8250518d90ff465d4add"; ACTIVE_TREE="2465cec622ac3e958c47969aa7a2a6869ad97d6f"
NATIVE=(("C27AD3C10987FCDF001272E0","Development"),("C27AD3C20987FCDF001272E0","Deployment"),("C27AD3C30987FCDF001272E0","Default"),("C27AD3C50987FCDF001272E0","Development"),("C27AD3C60987FCDF001272E0","Deployment"),("C27AD3C70987FCDF001272E0","Default"))
PROJECT_CONFIGS=(("C27AD3C90987FCDF001272E0","Development"),("C27AD3CA0987FCDF001272E0","Deployment"),("C27AD3CB0987FCDF001272E0","Default"))
def git(*args): return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()
def block(s,i,n): a=s.index("\t\t"+i+" /* "+n+" */ = {"); b=s.index("\n\t\t};",a); return s[a:b]
def blobs(t):
    out={}
    for line in git("ls-tree","-r",t).splitlines():
        meta,path=line.split("\t",1); mode,kind,sha=meta.split()
        if kind=="blob": out[path]=(mode,sha)
    return out
class PKCS12PPC32Tests(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(git("rev-parse","HEAD:"+RELEASE_ROOT),RELEASE_TREE); self.assertEqual(git("rev-parse","HEAD:"+RELEASE_ROOT+"/"+PROJECT),RELEASE_PROJECT_BLOB); self.assertEqual(git("rev-parse","HEAD:"+ACTIVE_ROOT),ACTIVE_TREE)
        self.assertEqual(json.loads(MANIFEST.read_text())["active_tree_sha"],ACTIVE_TREE)
    def test_exact_delta(self):
        r=RELEASE.read_text(encoding="latin-1"); a=ACTIVE.read_text(encoding="latin-1"); e=r
        for i,n in NATIVE:
            old=block(e,i,n); self.assertNotIn("ARCHS =",old); self.assertNotIn("VALID_ARCHS =",old)
            new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1).replace("\t\t\t\tPRODUCT_NAME = security_pkcs12;","\t\t\t\tPRODUCT_NAME = security_pkcs12;\n\t\t\t\tVALID_ARCHS = ppc;",1)
            e=e.replace(old,new,1)
        self.assertEqual(a,e)
        p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+ACTIVE_ROOT+"/"+PROJECT,tofile="b/"+ACTIVE_ROOT+"/"+PROJECT)); self.assertEqual(PATCH.read_text(),p)
    def test_boundaries(self):
        s=ACTIVE.read_text(encoding="latin-1")
        for i,n in NATIVE:
            b=block(s,i,n); self.assertEqual(b.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(b.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
        for i,n in PROJECT_CONFIGS:
            b=block(s,i,n); self.assertNotIn("ARCHS =",b); self.assertNotIn("VALID_ARCHS =",b)
    def test_project_only(self):
        a=blobs("HEAD:"+ACTIVE_ROOT); r=blobs("HEAD:"+RELEASE_ROOT); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{PROJECT})
if __name__=="__main__": unittest.main()
