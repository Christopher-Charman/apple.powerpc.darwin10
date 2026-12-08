"""Static source audit for Apple's unchanged pam_modules-76 PowerPC path."""
import json,subprocess,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/pam_modules-76"
RR="src/releases/10.6.8/pam_modules-76"
TREE="38ffb8f6fe2216e4f0f2f93a0a5d4dcb8932ca71"
MODULES=("pam_uwtmp","pam_serialnumber","pam_launchd","pam_sacl","pam_nologin",
         "pam_rootok","pam_env","pam_group","pam_krb5","pam_opendirectory",
         "pam_mount","pam_self")
MANIFEST=ROOT/"patches/pam_modules-76-ppc-source-audit.json"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class PAMModules76PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_shared_defs_propagate_all_rc_archs(self):
        s=(ROOT/AR/"PAMModule.defs").read_text(encoding="latin-1")
        arch='$(foreach arch,$(RC_ARCHS),-arch $(arch))'
        self.assertIn("Extra_CC_Flags",s)
        self.assertIn(arch,s)
        self.assertIn("Extra_LD_Libraries",s)
        self.assertGreaterEqual(s.count(arch),2)
        self.assertNotIn("VALID_ARCHS",s)

    def test_shipping_modules_include_shared_defs(self):
        top=(ROOT/AR/"GNUmakefile").read_text(encoding="latin-1")
        for name in MODULES:
            self.assertIn(name,top)
            s=(ROOT/AR/name/"GNUmakefile").read_text(encoding="latin-1")
            self.assertIn("include ../PAMModule.defs",s,name)

    def test_no_intel_only_source_selector(self):
        for needle in ("__i386__","__x86_64__"):
            p=subprocess.Popen(
                ["git","grep","-n","-F",needle,"HEAD","--",AR],
                cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                universal_newlines=True)
            out,_=p.communicate()
            self.assertEqual(p.returncode,1,out)

    def test_pinned_blobs_and_manifest(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/GNUmakefile"),
                         "27f858e1920d53833d54bfddbac9d252cb92cf78")
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/PAMModule.defs"),
                         "6fbd5f065832331d4fab005102db8711c0f160c1")
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["compile_rc_archs"])
        self.assertTrue(m["architecture_review"]["link_rc_archs"])
        self.assertFalse(m["architecture_review"]["intel_only_selector"])

if __name__=="__main__":
    unittest.main()
