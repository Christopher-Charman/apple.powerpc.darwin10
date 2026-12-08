"""Static source audit for Apple's unchanged pyOpenSSL-3 PowerPC path."""
import json,subprocess,tarfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/pyOpenSSL-3"
RR="src/releases/10.6.8/pyOpenSSL-3"
TREE="1d160e5d9a35b617fb2d8d2b2bc48db4becbbc20"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

def member(tf,suffix):
    n=next(x for x in tf.getnames() if x.endswith(suffix))
    return tf.extractfile(n).read().decode("latin-1")

class PyOpenSSL3PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_xbs_architecture_flags_reach_distutils_environment(self):
        wrapper=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        common=(ROOT/"src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        implicit=(ROOT/"src/powerpc/CoreOSMakefiles-63/Standard/Implicit.make").read_text(encoding="latin-1")
        self.assertIn("ReleaseControl/Common.make",wrapper)
        self.assertIn("$(Environment) $(PYTHON) setup.py build",wrapper)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)",common)
        self.assertIn('Environment += CFLAGS="$(CFLAGS)"',common)
        self.assertIn('Environment += LDFLAGS="$(LDFLAGS)"',common)
        self.assertIn("CFLAGS   = $(CC_Flags)",implicit)
        self.assertIn("LDFLAGS  = $(LD_Flags)",implicit)

    def test_packaged_extensions_have_no_cpu_or_endian_split(self):
        with tarfile.open(str(ROOT/AR/"pyOpenSSL-0.7.tar.gz"),"r:gz") as tf:
            setup=member(tf,"/setup.py")
            native=[]
            for name in tf.getnames():
                if "/src/" in name and name.endswith((".c",".h")):
                    native.append(tf.extractfile(name).read().decode("latin-1"))
        self.assertIn("mkExtension('crypto')",setup)
        self.assertIn("mkExtension('rand')",setup)
        self.assertIn("mkExtension('SSL')",setup)
        joined="\n".join(native)
        for token in ("__i386__","__x86_64__","__ppc__","WORDS_BIGENDIAN","BYTE_ORDER"):
            self.assertNotIn(token,joined)

    def test_apple_patch_stack_has_no_cpu_narrowing(self):
        for needle in ("__i386__","__x86_64__","__ppc__","powerpc","ppc64"):
            p=subprocess.Popen(
                ["git","grep","-n","-i","-F",needle,"HEAD","--",AR+"/patches"],
                cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                universal_newlines=True)
            out,_=p.communicate()
            self.assertEqual(p.returncode,1,out)

    def test_manifest_and_pinned_blobs(self):
        expected={
          "Makefile":"efa9d78aa77a2490d4be8b8bbb5e26bffcb7612d",
          "pyOpenSSL-0.7.tar.gz":"ee3946ce6b88af1f4763d2c17c6a3c9290e115a0",
          "patches/CVSid.patch":"a7b7f0bd5bce79994ff68b41f77f2213c6c4283c",
          "patches/PyObject.patch":"18c1b581cfc23313f86dd9e46165c36d12bb8e9a",
          "patches/unused.patch":"bf4855f44a0debea53d428ff1569e8010231c811",
        }
        for path,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+path),sha,path)
        m=json.loads((ROOT/"patches/pyOpenSSL-3-ppc-source-audit.json").read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["xbs_cflags"])
        self.assertTrue(m["architecture_review"]["xbs_ldflags"])
        self.assertFalse(m["architecture_review"]["cpu_source_selector"])

if __name__=="__main__":
    unittest.main()
