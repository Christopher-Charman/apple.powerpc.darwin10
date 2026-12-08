"""Static source/package audit for security_certificates-50002."""
import json,subprocess,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/security_certificates-50002"
RR="src/releases/10.6.8/security_certificates-50002"
TREE="0fc57a585b04df9cd1db0d11139dbe03f2210cfa"
M=ROOT/"patches/security_certificates-50002-ppc-source-audit.json"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class SecurityCertificates50002PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_no_compiled_xcode_target(self):
        p=(ROOT/AR/"security_certificates.xcodeproj/project.pbxproj").read_text(encoding="latin-1")
        self.assertIn("PBXAggregateTarget",p)
        self.assertIn("PBXLegacyTarget",p)
        self.assertNotIn("PBXNativeTarget",p)
        self.assertNotIn("PBXSourcesBuildPhase",p)

    def test_make_build_is_null(self):
        s=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("build:\n\t@echo null build.",s)
        self.assertIn("installhdrs:\n\t@echo null installhdrs.",s)
        self.assertIn("installsrc:\n\t@echo null installsrc.",s)
        self.assertNotIn("$(CC)",s)
        self.assertNotIn("$(CXX)",s)

    def test_no_compilable_or_macho_payload(self):
        compile_suffixes=(".c",".cc",".cpp",".cxx",".m",".mm",".s",".S")
        paths=[]
        for line in g("ls-tree","-r","--name-only","HEAD:"+AR).splitlines():
            paths.append(line)
        self.assertFalse([p for p in paths if p.endswith(compile_suffixes)])
        magics={
            b"\xfe\xed\xfa\xce",b"\xce\xfa\xed\xfe",
            b"\xfe\xed\xfa\xcf",b"\xcf\xfa\xed\xfe",
            b"\xca\xfe\xba\xbe",b"\xbe\xba\xfe\xca"
        }
        offenders=[]
        for p in paths:
            fp=ROOT/AR/p
            if fp.is_file() and fp.read_bytes()[:4] in magics:
                offenders.append(p)
        self.assertEqual(offenders,[])

    def test_manifest_and_final_delta(self):
        m=json.loads(M.read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["upstream_commit_count"],1)
        self.assertEqual(len(m["final_snow_delta_files"]),21)
        self.assertFalse(m["architecture_review"]["native_target"])
        self.assertFalse(m["architecture_review"]["macho_payload"])

if __name__=="__main__":
    unittest.main()
