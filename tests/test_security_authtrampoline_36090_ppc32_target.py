"""Source-only guard for security_authtrampoline-36090 PPC32 target."""
import difflib,json,subprocess,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/security_authtrampoline-36090"
RR="src/releases/10.6.8/security_authtrampoline-36090"
P="security_authtrampoline.xcodeproj/project.pbxproj"
A=ROOT/AR/P
R=ROOT/RR/P
PATCH=ROOT/"patches/security_authtrampoline-36090-ppc32-target.patch"
M=ROOT/"patches/security_authtrampoline-36090-ppc32-target.json"
RT="47ad97f943cf2676a9d4ef5c10e1ebfba4cc1c4f"
RB="0315141db949c4243372bfd1f86e9798dd9166bb"
AT="24470742d0f52de30d6140d579582e9900c1dd62"
AB="9f20cfd9a67acd1bf9aee035975b0a23e72a200d"
SRC="76fc1739f36c42ccc9cb3fa93d2e718078c9fb25"
N=(("C27AD43A0987FCE9001272E0","Development"),
   ("C27AD43B0987FCE9001272E0","Deployment"),
   ("C27AD43C0987FCE9001272E0","Default"))
PC=(("C27AD43E0987FCE9001272E0","Development"),
    ("C27AD43F0987FCE9001272E0","Deployment"),
    ("C27AD4400987FCE9001272E0","Default"))

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

def block(s,i,n):
    x=s.index("\t\t"+i+" /* "+n+" */ = {")
    return s[x:s.index("\n\t\t};",x)]

def blobs(t):
    out={}
    for line in g("ls-tree","-r",t).splitlines():
        meta,path=line.split("\t",1)
        mode,kind,sha=meta.split()
        if kind=="blob":
            out[path]=(mode,sha)
    return out

class AuthTrampolinePPC32(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),RT)
        self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB)
        self.assertEqual(g("rev-parse","HEAD:"+AR),AT)
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+P),AB)
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/src/AuthorizationTrampoline.cpp"),SRC)

    def test_exact_project_delta(self):
        r=R.read_text(encoding="latin-1")
        a=A.read_text(encoding="latin-1")
        expected=r
        for ident,name in N:
            old=block(expected,ident,name)
            self.assertNotIn("ARCHS =",old)
            self.assertNotIn("VALID_ARCHS =",old)
            new=old.replace("\t\t\t\tCURRENT_PROJECT_VERSION = 36090;",
                            "\t\t\t\tARCHS = ppc;\n\t\t\t\tCURRENT_PROJECT_VERSION = 36090;",1)
            new=new.replace('\t\t\t\tVERSIONING_SYSTEM = "apple-generic";',
                            '\t\t\t\tVALID_ARCHS = ppc;\n\t\t\t\tVERSIONING_SYSTEM = "apple-generic";',1)
            expected=expected.replace(old,new,1)
        self.assertEqual(a,expected)
        generated="".join(difflib.unified_diff(
            r.splitlines(keepends=True),a.splitlines(keepends=True),
            fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P))
        self.assertEqual(PATCH.read_text(),generated)
        added=[x for x in generated.splitlines() if x.startswith("+") and not x.startswith("+++")]
        self.assertEqual(len(added),6)

    def test_target_and_project_boundaries(self):
        s=A.read_text(encoding="latin-1")
        for ident,name in N:
            q=block(s,ident,name)
            self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1)
            self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
        for ident,name in PC:
            q=block(s,ident,name)
            self.assertNotIn("ARCHS =",q)
            self.assertNotIn("VALID_ARCHS =",q)

    def test_project_only_mutation(self):
        a=blobs("HEAD:"+AR)
        r=blobs("HEAD:"+RR)
        self.assertEqual(set(a),set(r))
        self.assertEqual({p for p in a if a[p]!=r[p]},{P})
        for p in a:
            if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S")):
                self.assertEqual(a[p],r[p],p)

    def test_source_delta_and_manifest(self):
        source=(ROOT/AR/"src/AuthorizationTrampoline.cpp").read_text(encoding="latin-1")
        self.assertIn("#include <Security/AuthorizationTags.h>",source)
        self.assertIn("#define EXECUTERIGHT kAuthorizationRightExecute",source)
        self.assertIn("h2n(OSStatus(errAuthorizationToolExecuteFailure))",source)
        m=json.loads(M.read_text())
        self.assertEqual(m["mutation"],"project-build-settings-only")
        self.assertEqual(m["active_tree_sha"],AT)
        self.assertEqual(m["accepted_target"]["archs"],["ppc"])
        self.assertEqual(m["accepted_target"]["valid_archs"],["ppc"])
        self.assertFalse(m["project_configuration_boundary"]["changed"])
        self.assertFalse(m["source_delta_review"]["material_architecture_sensitive_additions_found"])

if __name__=="__main__":
    unittest.main()
