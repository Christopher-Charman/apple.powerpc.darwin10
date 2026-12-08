"""Source-only guard for security_certtool-36090 PPC32 target."""
import difflib,json,subprocess,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/security_certtool-36090"
RR="src/releases/10.6.8/security_certtool-36090"
P="security_certtool.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P
PATCH=ROOT/"patches/security_certtool-36090-ppc32-target.patch"
M=ROOT/"patches/security_certtool-36090-ppc32-target.json"
RT="01cc67e5318982be96af28751d69d479ed71e35c"
RB="19d1652a024ae8c1024666f8fb547f51653d97a9"
AT="87843a3b8171196765ba7b4ba755bf16c74dac66"
AB="77e7cbf01e4f11d4132dd40f202d6649306f850b"
N=(("C27AD4520987FCE9001272E0","Development"),
   ("C27AD4530987FCE9001272E0","Deployment"),
   ("C27AD4540987FCE9001272E0","Default"))
PC=(("C27AD4560987FCE9001272E0","Development"),
    ("C27AD4570987FCE9001272E0","Deployment"),
    ("C27AD4580987FCE9001272E0","Default"))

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
        if kind=="blob": out[path]=(mode,sha)
    return out

class CerttoolPPC32(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),RT)
        self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB)
        self.assertEqual(g("rev-parse","HEAD:"+AR),AT)
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+P),AB)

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
        a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR)
        self.assertEqual(set(a),set(r))
        self.assertEqual({p for p in a if a[p]!=r[p]},{P})
        for p in a:
            if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S")):
                self.assertEqual(a[p],r[p],p)

    def test_snow_source_delta_preserved(self):
        pins={
          "src/CertTool.cpp":"72e883b0cb518458f27e6017a18f3a8ca9117054",
          "src/CertUI.cpp":"ccb962a53159a6ff2c300566f90063fb5f4cdab2",
          "src/CertUI.h":"bbda86beccc475a54d0778f2f95be71dd96aa812"
        }
        for p,sha in pins.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),sha,p)
        ui=(ROOT/AR/"src/CertUI.cpp").read_text(encoding="latin-1")
        hdr=(ROOT/AR/"src/CertUI.h").read_text(encoding="latin-1")
        self.assertIn("CSSM_ALGID_ECDSA",ui)
        self.assertIn("kKeyUseDerive",ui)
        self.assertIn("#define kKeyUseDerive",hdr)

    def test_manifest(self):
        m=json.loads(M.read_text())
        self.assertEqual(m["mutation"],"project-build-settings-only")
        self.assertEqual(m["active_tree_sha"],AT)
        self.assertEqual(m["accepted_target"]["archs"],["ppc"])
        self.assertFalse(m["project_configuration_boundary"]["changed"])
        self.assertFalse(m["source_delta_review"]["material_architecture_sensitive_additions_found"])

if __name__=="__main__":
    unittest.main()
