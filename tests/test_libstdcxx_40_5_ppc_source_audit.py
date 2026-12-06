"""Static source audit for Apple's unchanged libstdcxx_40-5 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libstdcxx_40-5"
RR="src/releases/10.6.8/libstdcxx_40-5"
TREE="498ad57eb47cf7a9776263bd1fa6e14fe8d84d39"
MANIFEST=ROOT/"patches/libstdcxx_40-5-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git",*args],cwd=str(ROOT),universal_newlines=True).strip()

class Libstdcxx40PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_blobs(self):
        expected={
          "Makefile":"1099a9f179166cbd8038e46f99b62f7e7380bf58",
          "GNUSource.make":"d63907474c1f7ddf8ee564e13d70985d84140182",
          "libstdcxx/gcc/config/rs6000/t-darwin8":"873da5deadc9896778d5cbee7cadcc6cde95225a",
          "libstdcxx/gcc/config/rs6000/t-darwin":"74ded0f279324cb8ad1e17a6a0d628d67ed5b14e",
        }
        for path,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+path),sha,path)
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+path),sha,path)

    def test_per_architecture_wrapper(self):
        make=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        gnu=(ROOT/AR/"GNUSource.make").read_text(encoding="latin-1")
        self.assertIn("Extra_Configure_Flags = --disable-multilib",make)
        self.assertIn("--host `echo $$arch | $(TRANSLATE_ARCH)`-apple-darwin$(DARWIN_VERS)",make)
        self.assertIn("--target `echo $$arch | $(TRANSLATE_ARCH)`-apple-darwin$(DARWIN_VERS)",make)
        self.assertGreaterEqual(gnu.count("for arch in $(RC_ARCHS)"),3)
        self.assertIn("./merge-lipo `for arch in $(RC_ARCHS)",gnu)

    def test_ppc64_output_path_is_explicit(self):
        make=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        darwin=(ROOT/AR/"libstdcxx/gcc/config/rs6000/t-darwin").read_text(encoding="latin-1")
        self.assertIn("for arch64 in ppc64 x86_64",make)
        self.assertIn("for t in powerpc powerpc64 i686 x86_64",make)
        self.assertIn("powerpc64-apple-darwin$(CUR_OS_VERS)",make)
        self.assertIn("libgcc-ppc64.ver",darwin)

    def test_no_libstdcxx39_style_ppc64_suppression(self):
        make=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertNotIn("noppc64.patch",make)
        tracked=g("ls-tree","-r","--name-only","HEAD:"+AR).splitlines()
        self.assertFalse(any(p.endswith("/noppc64.patch") or p=="noppc64.patch" for p in tracked))
        td=(ROOT/AR/"libstdcxx/gcc/config/rs6000/t-darwin8").read_text(encoding="latin-1")
        self.assertIn("# MULTILIB_OPTIONS = m64",td)
        self.assertIn("# MULTILIB_DIRNAMES = ppc64",td)

    def test_manifest_classifies_no_mutation(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertFalse(m["architecture_review"]["noppc64_patch_present"])
        self.assertTrue(m["architecture_review"]["ppc64_post_install"])

if __name__=="__main__":
    unittest.main()
