"""Source-only guard for libsecurity_smime-36873 PPC32 target selection."""

import difflib, json, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ACTIVE_ROOT="src/powerpc/libsecurity_smime-36873"; RELEASE_ROOT="src/releases/10.6.8/libsecurity_smime-36873"
PROJECT="libsecurity_smime.xcodeproj/project.pbxproj"
ACTIVE=ROOT/ACTIVE_ROOT/PROJECT; RELEASE=ROOT/RELEASE_ROOT/PROJECT
PATCH=ROOT/"patches/libsecurity_smime-36873-ppc32-targets.patch"; MANIFEST=ROOT/"patches/libsecurity_smime-36873-ppc32-targets.json"
RELEASE_TREE="551e84b848ef04f7a007eadc604e1ebc0b15d75d"; RELEASE_PROJECT="46390d19fbac8796c73a498745eeeadc84425fd3"; ACTIVE_TREE="3344b9035371d951923b7cc8172075ec12ad7372"
NATIVE=(("C23B0CCE09A298C100B7FCED","Development"),("C23B0CCF09A298C100B7FCED","Deployment"),("C23B0CD009A298C100B7FCED","Build Folder"),("C23B0CD109A298C100B7FCED","normal with debug"),("C23B0CD209A298C100B7FCED","Default"),("C23B0CD409A298C100B7FCED","Development"),("C23B0CD509A298C100B7FCED","Deployment"),("C23B0CD609A298C100B7FCED","Build Folder"),("C23B0CD709A298C100B7FCED","normal with debug"),("C23B0CD809A298C100B7FCED","Default"))
PROJECT_CONFIGS=(("C23B0CDA09A298C100B7FCED","Development"),("C23B0CDB09A298C100B7FCED","Deployment"),("C23B0CDC09A298C100B7FCED","Build Folder"),("C23B0CDD09A298C100B7FCED","normal with debug"),("C23B0CDE09A298C100B7FCED","Default"))
AGG=(("054049910A3769AC0035F195","Development"),("054049920A3769AC0035F195","Deployment"),("054049930A3769AC0035F195","Build Folder"),("054049940A3769AC0035F195","normal with debug"),("054049950A3769AC0035F195","Default"))
def git(*args): return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()
def block(s,i,n): a=s.index("\t\t"+i+" /* "+n+" */ = {"); b=s.index("\n\t\t};",a); return s[a:b]
def blobs(t):
    out={}
    for line in git("ls-tree","-r",t).splitlines():
        meta,path=line.split("\t",1); mode,kind,sha=meta.split()
        if kind=="blob": out[path]=(mode,sha)
    return out
class SMIMEPPC32Tests(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(git("rev-parse","HEAD:"+RELEASE_ROOT),RELEASE_TREE); self.assertEqual(git("rev-parse","HEAD:"+RELEASE_ROOT+"/"+PROJECT),RELEASE_PROJECT); self.assertEqual(git("rev-parse","HEAD:"+ACTIVE_ROOT),ACTIVE_TREE)
        self.assertEqual(json.loads(MANIFEST.read_text())["active_tree_sha"],ACTIVE_TREE)
    def test_exact_delta(self):
        r=RELEASE.read_text(encoding="latin-1"); a=ACTIVE.read_text(encoding="latin-1"); e=r
        for i,n in NATIVE:
            old=block(e,i,n); self.assertNotIn("ARCHS =",old); self.assertNotIn("VALID_ARCHS =",old)
            new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1).replace("\t\t\t\tPRODUCT_NAME = security_smime;","\t\t\t\tPRODUCT_NAME = security_smime;\n\t\t\t\tVALID_ARCHS = ppc;",1)
            e=e.replace(old,new,1)
        self.assertEqual(a,e)
        p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+ACTIVE_ROOT+"/"+PROJECT,tofile="b/"+ACTIVE_ROOT+"/"+PROJECT)); self.assertEqual(PATCH.read_text(),p)
    def test_boundaries(self):
        s=ACTIVE.read_text(encoding="latin-1")
        for i,n in NATIVE:
            b=block(s,i,n); self.assertEqual(b.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(b.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
        for i,n in PROJECT_CONFIGS+AGG:
            b=block(s,i,n); self.assertNotIn("ARCHS =",b); self.assertNotIn("VALID_ARCHS =",b)
    def test_project_only(self):
        a=blobs("HEAD:"+ACTIVE_ROOT); r=blobs("HEAD:"+RELEASE_ROOT); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{PROJECT})
if __name__=="__main__": unittest.main()
