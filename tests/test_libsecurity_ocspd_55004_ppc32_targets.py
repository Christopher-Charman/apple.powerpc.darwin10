"""Source-only guard for libsecurity_ocspd-55004 PPC32 target selection."""

import difflib, json, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ACTIVE_ROOT="src/powerpc/libsecurity_ocspd-55004"
RELEASE_ROOT="src/releases/10.6.8/libsecurity_ocspd-55004"
PROJECT="libsecurity_ocspd.xcodeproj/project.pbxproj"
ACTIVE=ROOT/ACTIVE_ROOT/PROJECT; RELEASE=ROOT/RELEASE_ROOT/PROJECT
PATCH=ROOT/"patches/libsecurity_ocspd-55004-ppc32-targets.patch"
MANIFEST=ROOT/"patches/libsecurity_ocspd-55004-ppc32-targets.json"
RELEASE_TREE="33da1264b2a21dda67cc1b36bd9d7157d632e389"
RELEASE_PROJECT_BLOB="10cba5ede35160d12570a283e096634fd9cf8b91"
ACTIVE_TREE="77332325c6c623b2da83c8faffba7c80118fb37b"
NATIVE=(("C27AD3B30987FCDF001272E0","Development"),("C27AD3B40987FCDF001272E0","Deployment"),("C27AD3B50987FCDF001272E0","Default"),("C27AD3B70987FCDF001272E0","Development"),("C27AD3B80987FCDF001272E0","Deployment"),("C27AD3B90987FCDF001272E0","Default"))
MIG=(("C27AD3AF0987FCDF001272E0","Development"),("C27AD3B00987FCDF001272E0","Deployment"),("C27AD3B10987FCDF001272E0","Default"))
PROJECT_CONFIGS=(("C27AD3BB0987FCDF001272E0","Development"),("C27AD3BC0987FCDF001272E0","Deployment"),("C27AD3BD0987FCDF001272E0","Default"))

def git(*args): return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()
def block(s,i,n):
    a=s.index("\t\t"+i+" /* "+n+" */ = {"); b=s.index("\n\t\t};",a); return s[a:b]
def blobs(t):
    out={}
    for line in git("ls-tree","-r",t).splitlines():
        meta,path=line.split("\t",1); mode,kind,sha=meta.split()
        if kind=="blob": out[path]=(mode,sha)
    return out

class OCSPDPPC32Tests(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(git("rev-parse","HEAD:"+RELEASE_ROOT),RELEASE_TREE)
        self.assertEqual(git("rev-parse","HEAD:"+RELEASE_ROOT+"/"+PROJECT),RELEASE_PROJECT_BLOB)
        self.assertEqual(git("rev-parse","HEAD:"+ACTIVE_ROOT),ACTIVE_TREE)
        m=json.loads(MANIFEST.read_text()); self.assertEqual(m["active_tree_sha"],ACTIVE_TREE)
    def test_exact_delta(self):
        r=RELEASE.read_text(encoding="latin-1"); a=ACTIVE.read_text(encoding="latin-1"); e=r
        for i,n in NATIVE:
            old=block(e,i,n); self.assertNotIn("ARCHS =",old); self.assertNotIn("VALID_ARCHS =",old)
            new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1)
            new=new.replace("\t\t\t\tPRODUCT_NAME = security_ocspd;","\t\t\t\tPRODUCT_NAME = security_ocspd;\n\t\t\t\tVALID_ARCHS = ppc;",1)
            e=e.replace(old,new,1)
        self.assertEqual(a,e)
        p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+ACTIVE_ROOT+"/"+PROJECT,tofile="b/"+ACTIVE_ROOT+"/"+PROJECT))
        self.assertEqual(PATCH.read_text(),p)
    def test_boundaries(self):
        s=ACTIVE.read_text(encoding="latin-1")
        for i,n in NATIVE:
            b=block(s,i,n); self.assertEqual(b.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(b.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
        for i,n in MIG+PROJECT_CONFIGS:
            b=block(s,i,n); self.assertNotIn("ARCHS =",b); self.assertNotIn("VALID_ARCHS =",b)
    def test_project_only(self):
        a=blobs("HEAD:"+ACTIVE_ROOT); r=blobs("HEAD:"+RELEASE_ROOT); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{PROJECT})

if __name__=="__main__": unittest.main()
