"""Static source audit for Apple's unchanged rcs-14 PowerPC path."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/rcs-14"
RR="src/releases/10.6.8/rcs-14"
TREE="6a4e0fba40bee330e5609fc9f6466b859d472291"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class RCS14PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_gnu_build_inherits_xbs_architecture(self):
        s=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("ReleaseControl/GNUSource.make",s)
        self.assertNotIn("ARCHS =",s)
        self.assertNotIn("VALID_ARCHS",s)

    def test_configuration_uses_native_width_types(self):
        s=(ROOT/AR/"rcs/src/conf.sh").read_text(encoding="latin-1")
        self.assertIn("mode_t off_t pid_t sig_atomic_t size_t ssize_t time_t uid_t",s)
        h=(ROOT/AR/"rcs/src/rcsbase.h").read_text(encoding="latin-1")
        self.assertIn("Ioffset_type size_t",h)

    def test_no_cpu_specific_source_selector(self):
        for needle in ("__i386__","__x86_64__","__ppc__","__ppc64__","powerpc"):
            p=subprocess.Popen(
                ["git","grep","-n","-i","-F",needle,"HEAD","--",AR+"/rcs/src"],
                cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                universal_newlines=True)
            out,_=p.communicate()
            self.assertEqual(p.returncode,1,out)

    def test_manifest(self):
        m=json.loads((ROOT/"patches/rcs-14-ppc-source-audit.json").read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["native_type_configuration"])
        self.assertFalse(m["architecture_review"]["cpu_source_selector"])

if __name__=="__main__":
    unittest.main()
