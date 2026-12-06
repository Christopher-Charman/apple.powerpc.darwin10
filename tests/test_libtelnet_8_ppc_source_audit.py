"""Static source audit for unchanged libtelnet-8 PPC32 selection."""
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libtelnet-8"
RR="src/releases/10.6.8/libtelnet-8"
TREE="382c871cb9284d7a61b78fc21f4504b6f9d82e26"
M=ROOT/"patches/libtelnet-8-ppc-source-audit.json"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class LibTelnetPPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_public_blobs(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/Makefile"),"01ab35e01a6f5577cb0ce550a5ee947ad544da1a")
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/auth.c"),"f10e6ecde752aa7048788585095abe8f7ca8c3b4")

    def test_staticlib_inherits_release_control_arches(self):
        make=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        common=(ROOT/"src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        implicit=(ROOT/"src/powerpc/CoreOSMakefiles-63/Standard/Implicit.make").read_text(encoding="latin-1")
        bsd=(ROOT/"src/powerpc/CoreOSMakefiles-63/ReleaseControl/BSDCommon.make").read_text(encoding="latin-1")
        self.assertRegex(make,r"(?m)^ProductType\s*=\s*staticlib$")
        self.assertIn("CoreOS/ReleaseControl/BSDCommon.make",make)
        self.assertNotRegex(make,r"(?m)^\s*RC_ARCHS\s*=")
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)",common)
        self.assertIn("CC_Flags  = $(CC_Archs)",implicit)
        self.assertIn("CMD=\"$(LIBTOOL) -static",bsd)

    def test_snow_encryption_guard_matches_flags(self):
        make=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        auth=(ROOT/AR/"auth.c").read_text(encoding="latin-1")
        self.assertIn("# -DENCRYPTION -DDES_ENCRYPTION -DKRB4",make)
        self.assertRegex(auth,r"#ifdef\s+ENCRYPTION\s*\n\s*auth_encrypt_user\(savename\);\s*\n#endif")

    def test_no_source_architecture_branch(self):
        tokens=re.compile(r"__i386__|__x86_64__|__ppc__|__ppc64__|\bARCHS\b|\bVALID_ARCHS\b")
        names=g("ls-tree","-r","--name-only","HEAD:"+AR).splitlines()
        for rel in names:
            if rel.endswith((".c",".h",".m",".mm",".s",".S")):
                data=(ROOT/AR/rel).read_text(encoding="latin-1")
                self.assertIsNone(tokens.search(data),rel)

    def test_manifest_records_no_mutation(self):
        m=json.loads(M.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["upstream_delta"]["architecture_neutral"])
        self.assertFalse(m["build_policy"]["component_rc_archs_override"])

if __name__=="__main__":
    unittest.main()
