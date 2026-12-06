"""Static source audit for unchanged libxslt-10.9.1 PowerPC source."""
import json, re, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libxslt-10.9.1"; RR="src/releases/10.6.8/libxslt-10.9.1"
TREE="cff2edcf28f212c50daf3058e1921d8bf4829540"
M=ROOT/"patches/libxslt-10.9.1-ppc-source-audit.json"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT)).decode("latin-1").strip()
def show(path): return g("show","HEAD:"+path)

class LibxsltPPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_public_blobs(self):
        exp={
          "Makefile":"2c2950b5aa84789bfb67626fcc02310998225bcd",
          "libxslt/config.h.in":"1b61d2bb71c887bdc97b50f4d534b4328179bb32",
          "libxslt/configure.in":"a7edf2b40f5f6d01a9e4656d9adc1fee72759ce3",
          "libxslt/libxslt/functions.c":"456fa1d7edee471140782202cd00050f3c3258f3",
        }
        for p,sha in exp.items(): self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),sha,p)

    def test_no_configure_fixed_endian_or_width(self):
        ch=show(AR+"/libxslt/config.h.in"); ci=show(AR+"/libxslt/configure.in")
        self.assertNotIn("WORDS_BIGENDIAN",ch)
        self.assertIsNone(re.search(r"(?m)^#undef SIZEOF_",ch))
        self.assertNotIn("AC_C_BIGENDIAN",ci)
        self.assertNotIn("AC_CHECK_SIZEOF",ci)

    def test_no_cpu_specific_source_branch(self):
        pat=re.compile(r"__i386__|__x86_64__|__ppc__|__ppc64__|CPU_TYPE_(I386|X86|POWERPC)")
        for rel in g("ls-tree","-r","--name-only","HEAD:"+AR+"/libxslt").splitlines():
            if rel.endswith((".c",".h")):
                self.assertIsNone(pat.search(show(AR+"/libxslt/"+rel)),rel)

    def test_generate_id_uses_darwin_abi_width(self):
        s=show(AR+"/libxslt/libxslt/functions.c")
        self.assertIn("long val;",s)
        self.assertIn("val = (long)((char *)cur - (char *)doc);",s)
        self.assertIn('sprintf((char *)str, "idp%ld", val);',s)
        self.assertNotIn("val = (unsigned long)((char *)cur - (char *)0);",s)

    def test_native_pointer_array_sizing(self):
        s=show(AR+"/libxslt/libxslt/attrvt.c")+show(AR+"/libxslt/libxslt/xslt.c")+show(AR+"/libxslt/libxslt/xsltutils.c")
        self.assertIn("sizeof(void *)",s)

    def test_manifest_records_reviewed_unchanged(self):
        m=json.loads(M.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["upstream_delta"]["architecture_neutral"])
        self.assertTrue(m["dependency_review"]["libxml2_ppc_source_accepted"])

if __name__=="__main__": unittest.main()
