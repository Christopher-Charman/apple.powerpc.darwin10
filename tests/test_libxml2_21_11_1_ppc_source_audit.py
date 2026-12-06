"""Static source audit for unchanged libxml2-21.11.1 PowerPC source."""
import json, re, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libxml2-21.11.1"; RR="src/releases/10.6.8/libxml2-21.11.1"
TREE="72340bc682b64623434ce3e69da19bc94712a3f2"
M=ROOT/"patches/libxml2-21.11.1-ppc-source-audit.json"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def show(path): return g("show","HEAD:"+path)

class Libxml2PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_public_blobs(self):
        exp={
          "Makefile":"132d96c794e21d39c21bac70eaf49b616a00b00c",
          "libxml2/config.h.in":"1285789027d41326883ef36acd5579d3acb0bb4f",
          "libxml2/configure.in":"0d42da0d1cb1effe8578c23fa9e19f1ab85a0474",
          "libxml2/parser.c":"3902e768df74c77b897247a0677cabe881ec6551",
          "libxml2/xpath.c":"6283a065bbf769988d24db5e5890b8f02c3efd96",
        }
        for p,sha in exp.items(): self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),sha,p)

    def test_no_configure_fixed_endian_or_width(self):
        ch=show(AR+"/libxml2/config.h.in")
        ci=show(AR+"/libxml2/configure.in")
        self.assertNotIn("WORDS_BIGENDIAN",ch)
        self.assertIsNone(re.search(r"(?m)^#undef SIZEOF_",ch))
        self.assertNotIn("AC_C_BIGENDIAN",ci)
        self.assertNotIn("AC_CHECK_SIZEOF",ci)

    def test_no_cpu_specific_source_branch(self):
        pat=re.compile(r"__i386__|__x86_64__|__ppc__|__ppc64__|CPU_TYPE_(I386|X86|POWERPC)")
        for rel in g("ls-tree","-r","--name-only","HEAD:"+AR+"/libxml2").splitlines():
            if rel.endswith((".c",".h")):
                self.assertIsNone(pat.search(show(AR+"/libxml2/"+rel)),rel)

    def test_native_width_and_network_order_paths(self):
        trio=show(AR+"/libxml2/trio.c")
        self.assertIn("sizeof(size_t) == sizeof(long)",trio)
        self.assertIn("sizeof(trio_pointer_t) == sizeof(long)",trio)
        nano=show(AR+"/libxml2/nanohttp.c")+show(AR+"/libxml2/nanoftp.c")
        self.assertIn("htons",nano)

    def test_manifest_records_reviewed_unchanged(self):
        m=json.loads(M.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["upstream_delta"]["architecture_neutral"])
        self.assertFalse(m["configure_abi_review"]["words_bigendian_macro"])
        self.assertFalse(m["configure_abi_review"]["sizeof_config_macros"])

if __name__=="__main__": unittest.main()
