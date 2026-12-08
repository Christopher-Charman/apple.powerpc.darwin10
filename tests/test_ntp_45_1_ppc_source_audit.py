"""Static source audit for Apple's unchanged ntp-45.1 PowerPC path."""
import json,subprocess,tarfile,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/ntp-45.1"
RR="src/releases/10.6.8/ntp-45.1"
TREE="da626e47a53627278df7cc007271e69baee3117b"
MANIFEST=ROOT/"patches/ntp-45.1-ppc-source-audit.json"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

def member(tf,suffix):
    name=next(n for n in tf.getnames() if n.endswith(suffix))
    return tf.extractfile(name).read().decode("latin-1")

class NTP451PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_xbs_architecture_path_is_inherited(self):
        wrapper=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        common=(ROOT/"src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        implicit=(ROOT/"src/powerpc/CoreOSMakefiles-63/Standard/Implicit.make").read_text(encoding="latin-1")
        self.assertIn("CoreOS/ReleaseControl/GNUSource.make",wrapper)
        self.assertNotIn("ARCHS =",wrapper)
        self.assertNotIn("VALID_ARCHS =",wrapper)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)",common)
        self.assertIn('Environment += CFLAGS="$(CFLAGS)"',common)
        self.assertIn("CFLAGS   = $(CC_Flags)",implicit)

    def test_packaged_source_is_powerpc_and_endian_aware(self):
        with tarfile.open(str(ROOT/AR/"ntp-4.2.4p4.tar.gz"),"r:gz") as tf:
            guess=member(tf,"/config.guess")
            sub=member(tf,"/config.sub")
            machine=member(tf,"/include/ntp_machine.h")
            fp=member(tf,"/include/ntp_fp.h")
        self.assertIn("*:Darwin:*:*)",guess)
        self.assertIn("UNAME_PROCESSOR=powerpc",guess)
        self.assertIn("powerpc | powerpc64",sub)
        self.assertIn("#ifdef\tWORDS_BIGENDIAN",machine)
        self.assertIn("XNTP_BIG_ENDIAN",machine)
        self.assertIn("XNTP_LITTLE_ENDIAN",machine)
        self.assertIn("#define\tHTONL_FP",fp)
        self.assertIn("htonl((h)->l_ui)",fp)
        self.assertIn("ntohl((n)->l_ui)",fp)

    def test_apple_patch_stack_has_no_cpu_narrowing(self):
        p=subprocess.Popen(
            ["git","grep","-n","-E","__i386__|__x86_64__|__ppc__|powerpc|ppc64|-arch[[:space:]]+(i386|x86_64)",
             "HEAD","--",AR+"/patches"],
            cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,universal_newlines=True)
        out,_=p.communicate()
        self.assertEqual(p.returncode,1,out)

    def test_pinned_blobs_and_manifest(self):
        expected={
          "Makefile":"8a9755f285d822bf4d1bce821dc37dba81758a71",
          "ntp-4.2.4p4.tar.gz":"c9d7d2563e29be73b28828e0cb98a81f99458bf0",
          "patches/ntpq.c.patch":"a0cf6d72373501e08825f9a92ecf6dabdd8180b0",
          "patches/ntp_io.c.patch":"dc082f1640b3efa1582ad7c914f8a47ab327ec5a",
          "patches/openssl.patch":"d448dd029ee6a4b2e06da6aa559544be5cda0ff2"
        }
        for path,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+path),sha,path)
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["network_order_serialization"])
        self.assertFalse(m["architecture_review"]["apple_patch_stack_intel_only"])

if __name__=="__main__":
    unittest.main()
