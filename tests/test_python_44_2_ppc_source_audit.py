"""Static source audit for Apple's unchanged python-44.2 PowerPC path."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/python-44.2"
RR="src/releases/10.6.8/python-44.2"
TREE="b36102e2b19c49c5b394f2a9185e6ac7bcfbae72"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class Python442PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_top_wrapper_propagates_selected_architectures(self):
        s=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("RC_CFLAGS = $(foreach A,$(RC_ARCHS),-arch $(A))",s)
        self.assertIn("RC_ARCHS='$(RC_ARCHS)'",s)

    def test_python26_and_python25_architecture_boundaries(self):
        p26=(ROOT/AR/"2.6/GNUmakefile").read_text(encoding="latin-1")
        p25=(ROOT/AR/"2.5/GNUmakefile").read_text(encoding="latin-1")
        self.assertIn("defarchflags = $(foreach u,$(union),-arch $(u))",p26)
        self.assertIn("filter-out %64,$(union)",p25)
        self.assertNotIn("filter-out ppc",p25)

    def test_distutils_and_configure_use_universal_archflags(self):
        syscfg=(ROOT/AR/"2.6/fix/sysconfig.py.ed").read_text(encoding="latin-1")
        conf=(ROOT/AR/"2.6/fix/configure.in.ed").read_text(encoding="latin-1")
        self.assertIn("archflags = get_config_var('ARCHFLAGS')",syscfg)
        self.assertIn("_config_vars['CFLAGS']",syscfg)
        self.assertIn("_config_vars['LDFLAGS']",syscfg)
        self.assertIn("ldshared = ldshared + ' ' + archflags",syscfg)
        self.assertIn("-arch_only",conf)

    def test_final_security_patches_are_cpu_neutral(self):
        paths=[
          AR+"/2.5/fix/CVE-2009-4134,CVE-2010-1449,CVE-2010-1450-rgbimg-int-overflow.patch",
          AR+"/2.5/fix/CVE-2010-1634,CVE-2010-2089-audioop-int-overflow.patch",
          AR+"/2.6/fix/CVE-2010-1634,CVE-2010-2089-audioop-int-overflow.patch",
        ]
        for path in paths:
            s=(ROOT/path).read_text(encoding="latin-1")
            for token in ("__i386__","__x86_64__","__ppc__","__ppc64__","powerpc"):
                self.assertNotIn(token,s,path)

    def test_manifest(self):
        m=json.loads((ROOT/"patches/python-44.2-ppc-source-audit.json").read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["python26_selected_arch_union"])
        self.assertTrue(m["architecture_review"]["python25_ppc32_preserved"])
        self.assertTrue(m["architecture_review"]["final_security_delta_cpu_neutral"])

if __name__=="__main__":
    unittest.main()
