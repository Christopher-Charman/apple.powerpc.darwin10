"""Static source audit for Apple's unchanged neon-11.1 PowerPC path."""
import json
import subprocess
import tarfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/neon-11.1"
RR="src/releases/10.6.8/neon-11.1"
TREE="0d1ee793108c0504e06a7cc2ada0d2155dd534c7"
MANIFEST=ROOT/"patches/neon-11.1-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

def member(tf,suffix):
    name=next(n for n in tf.getnames() if n.endswith(suffix))
    return tf.extractfile(name).read().decode("latin-1")

class Neon111PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_blobs(self):
        expected={
          "Makefile":"03db085bab51a8c608dc2e69faabbb3452876847",
          "neon-0.28.6.tar.gz":"d72c8ff91a0b739077f05428e326362d0815f8dd",
          "files/fix_config.h.ed":"4b51074ee94724d6a4989e8fa6ce7df34a415706",
          "files/remove_arch_flags.ed":"d46ec620b3013afd0af1698c27356a22112f06cc",
          "files/configure.diff":"2df6b3f1d26a45cdf4377053871fb4e045d7b817",
        }
        for p,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),sha,p)

    def test_wrapper_uses_xbs_architecture_flags(self):
        make=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        fix=(ROOT/AR/"files/fix_config.h.ed").read_text(encoding="latin-1")
        remove=(ROOT/AR/"files/remove_arch_flags.ed").read_text(encoding="latin-1")
        self.assertIn('CONFIGURE_ENV  = CFLAGS="$(RC_CFLAGS)',make)
        self.assertIn("#ifdef __LP64__",fix)
        self.assertIn("#define SIZEOF_LONG 8",fix)
        self.assertIn("#define SIZEOF_LONG 4",fix)
        self.assertIn("remove_arch_flags.ed",make)
        self.assertIn("g/-arch/s/-arch [a-z0-9_]* *//g",remove)

    def test_packaged_source_recognises_powerpc_and_big_endian(self):
        with tarfile.open(str(ROOT/AR/"neon-0.28.6.tar.gz"),"r:gz") as tf:
            guess=member(tf,"/config.guess")
            sub=member(tf,"/config.sub")
            config_h=member(tf,"/config.h.in")
            md5=member(tf,"/src/ne_md5.c")
        self.assertIn("*:Darwin:*:*)",guess)
        self.assertIn("unknown) UNAME_PROCESSOR=powerpc",guess)
        self.assertIn("powerpc | powerpc64",sub)
        self.assertIn("WORDS_BIGENDIAN",config_h)
        self.assertIn("#ifdef WORDS_BIGENDIAN",md5)

    def test_manifest_classifies_no_mutation(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["configure_receives_rc_cflags"])
        self.assertTrue(m["architecture_review"]["sizeof_long_compile_time_lp64_fix"])
        self.assertTrue(m["architecture_review"]["upstream_big_endian_paths"])

if __name__=="__main__":
    unittest.main()
