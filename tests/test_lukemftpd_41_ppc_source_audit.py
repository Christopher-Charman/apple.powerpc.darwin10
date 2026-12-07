"""Static source audit for Apple's unchanged lukemftpd-41 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/lukemftpd-41"
RR="src/releases/10.6.8/lukemftpd-41"
TREE="9600055f3d62fbf802b1cb6b7e1d009f448336bf"
MANIFEST=ROOT/"patches/lukemftpd-41-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

class Lukemftpd41PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_blobs(self):
        expected={
          "Makefile":"14f06fd3a70e03b688713774669ad459ac9a54a5",
          "tnftpd/build-aux/config.guess":"2e875813fe459be3f3b741314258e1a51df48d1b",
          "tnftpd/build-aux/config.sub":"1761d8bdf6307c02067b3581e183ba2fdef7e1fa",
          "tnftpd/configure.ac":"0fc0bc0e1dc31c246d5fdbe1df59778c4a27281c",
          "tnftpd/src/ftpd.c":"4a000f546775619b12592b9c59bf69b9a6632807",
        }
        for path,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+path),sha,path)

    def test_configure_has_no_fixed_endian_or_size_result(self):
        s=(ROOT/AR/"tnftpd/configure.ac").read_text(encoding="latin-1")
        for token in ("AC_C_BIGENDIAN","AC_CHECK_SIZEOF","WORDS_BIGENDIAN","SIZEOF_"):
            self.assertNotIn(token,s)

    def test_gnu_config_recognises_powerpc_darwin(self):
        guess=(ROOT/AR/"tnftpd/build-aux/config.guess").read_text(encoding="latin-1")
        sub=(ROOT/AR/"tnftpd/build-aux/config.sub").read_text(encoding="latin-1")
        self.assertIn("*:Darwin:*:*)",guess)
        self.assertIn("unknown) UNAME_PROCESSOR=powerpc",guess)
        self.assertIn("apple-darwin",guess)
        self.assertIn("powerpc | powerpc64",sub)
        self.assertIn("-darwin*",sub)

    def test_network_and_file_width_paths_are_portable(self):
        ftpd=(ROOT/AR/"tnftpd/src/ftpd.c").read_text(encoding="latin-1")
        inet=(ROOT/AR/"tnftpd/libnetbsd/inet_pton.c").read_text(encoding="latin-1")
        ext=(ROOT/AR/"tnftpd/src/extern.h").read_text(encoding="latin-1")
        self.assertIn("data_source.su_port = htons(port);",ftpd)
        self.assertIn("val = htonl(val);",inet)
        self.assertIn("dataconn(const char *, off_t, const char *);",ext)

    def test_manifest_classifies_no_mutation(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["config_guess_darwin_powerpc"])
        self.assertTrue(m["architecture_review"]["network_serialization_uses_network_byte_order"])
        self.assertFalse(m["architecture_review"]["apple_patch_stack_intel_only"])

if __name__=="__main__":
    unittest.main()
