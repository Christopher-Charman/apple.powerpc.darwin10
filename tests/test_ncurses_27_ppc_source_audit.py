"""Static source audit for Apple's unchanged ncurses-27 PowerPC path."""
import json
import subprocess
import tarfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/ncurses-27"
RR="src/releases/10.6.8/ncurses-27"
TREE="264f40283fb785d408b110bc141907867411eec4"
COMMON="src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make"
IMPLICIT="src/powerpc/CoreOSMakefiles-63/Standard/Implicit.make"
MANIFEST=ROOT/"patches/ncurses-27-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

def member(tf,suffix):
    name=next(n for n in tf.getnames() if n.endswith(suffix))
    return tf.extractfile(name).read().decode("latin-1")

class Ncurses27PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_component_and_build_policy_blobs(self):
        expected={
          AR+"/Makefile":"bd03232163ff748fb0a090fbfc8d49349e62a0e3",
          AR+"/ncurses-5.7.tar.gz":"d6916072d44221d9eda0f7e53c11c822e4335b44",
          COMMON:"0c5fda20e757bd6ca92d9d7487a0356bd59dbcd8",
          IMPLICIT:"c89ad0514415ad0cdb6526633613d492ba72109d",
        }
        for path,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+path),sha,path)

    def test_common_make_propagates_rc_archs_into_configure_cflags(self):
        common=(ROOT/COMMON).read_text(encoding="latin-1")
        implicit=(ROOT/IMPLICIT).read_text(encoding="latin-1")
        make=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)",common)
        self.assertIn('Environment += CFLAGS="$(CFLAGS)"',common)
        self.assertIn("CC_Flags  = $(CC_Archs)",implicit)
        self.assertIn("CFLAGS   = $(CC_Flags)",implicit)
        self.assertIn("$(Environment) $(SRCROOT)/$(Project)/configure",make)

    def test_packaged_gnu_config_recognises_powerpc_darwin(self):
        with tarfile.open(str(ROOT/AR/"ncurses-5.7.tar.gz"),"r:gz") as tf:
            guess=member(tf,"/config.guess")
            sub=member(tf,"/config.sub")
        self.assertIn("*:Darwin:*:*)",guess)
        self.assertIn("unknown) UNAME_PROCESSOR=powerpc",guess)
        self.assertIn("powerpc | powerpc64",sub)
        self.assertIn("-darwin*",sub)

    def test_terminfo_serialization_is_host_endian_independent(self):
        with tarfile.open(str(ROOT/AR/"ncurses-5.7.tar.gz"),"r:gz") as tf:
            write=member(tf,"/ncurses/tinfo/write_entry.c")
            read=member(tf,"/ncurses/tinfo/read_entry.c")
        self.assertIn("#define LITTLE_ENDIAN(p, x)",write)
        self.assertIn("LITTLE_ENDIAN(buf, MAGIC);",write)
        self.assertIn("LITTLE_ENDIAN(buf + 2 * i, Numbers[i]);",write)
        self.assertIn("LOW_MSB(buf + 2 * i)",read)
        self.assertIn("IS_NEG1(buf + 2 * i)",read)

    def test_manifest_classifies_10_6_8_source_unchanged(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["upstream_tag"],"ncurses-27")
        self.assertFalse(m["transient_snow_tag"]["canonical_10_6_8_baseline"])
        self.assertTrue(m["architecture_review"]["terminfo_explicit_little_endian_serialization"])

if __name__=="__main__":
    unittest.main()
