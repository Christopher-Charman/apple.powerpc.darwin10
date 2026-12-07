"""Static source audit for Apple's unchanged lukemftp-12 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/lukemftp-12"
RR="src/releases/10.6.8/lukemftp-12"
TREE="a3c5bc99f21e54829a8441a91954ae39005dcc45"
MANIFEST=ROOT/"patches/lukemftp-12-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

class Lukemftp12PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_blobs(self):
        expected={
          "Makefile":"e9849cd83e32a5b0207c52579ada01818e7a5cd9",
          "tnftp/build-aux/config.guess":"2e875813fe459be3f3b741314258e1a51df48d1b",
          "tnftp/build-aux/config.sub":"1761d8bdf6307c02067b3581e183ba2fdef7e1fa",
          "tnftp/src/progressbar.h":"22b67637e042c9e5c1ae165a6bb76c9e62fbb914",
          "tnftp/src/ftp.c":"6fb4f4210e54e4ab5bd37af46fb10659c44acdcf",
        }
        for path,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+path),sha,path)

    def test_configure_has_no_fixed_endian_or_size_result(self):
        s=(ROOT/AR/"tnftp/configure.ac").read_text(encoding="latin-1")
        for token in ("AC_C_BIGENDIAN","AC_CHECK_SIZEOF","WORDS_BIGENDIAN","SIZEOF_"):
            self.assertNotIn(token,s)

    def test_gnu_config_recognises_powerpc_darwin(self):
        guess=(ROOT/AR/"tnftp/build-aux/config.guess").read_text(encoding="latin-1")
        sub=(ROOT/AR/"tnftp/build-aux/config.sub").read_text(encoding="latin-1")
        self.assertIn("*:Darwin:*:*)",guess)
        self.assertIn("unknown) UNAME_PROCESSOR=powerpc",guess)
        self.assertIn("apple-darwin",guess)
        self.assertIn("powerpc | powerpc64",sub)
        self.assertIn("-darwin*",sub)

    def test_protocol_and_xsan_sizes_are_portable(self):
        ftp=(ROOT/AR/"tnftp/src/ftp.c").read_text(encoding="latin-1")
        pb=(ROOT/AR/"tnftp/src/progressbar.h").read_text(encoding="latin-1")
        self.assertIn("htonl(pack4(addr, 0))",ftp)
        self.assertIn("htons(pack2(port, 0))",ftp)
        self.assertIn("fst.fst_length = filesize - restart_point;",ftp)
        self.assertIn("off_t\tfilesize;",pb)
        self.assertIn("off_t\trestart_point;",pb)

    def test_manifest_classifies_no_mutation(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["config_guess_darwin_powerpc"])
        self.assertTrue(m["architecture_review"]["network_serialization_uses_network_byte_order"])

if __name__=="__main__":
    unittest.main()
