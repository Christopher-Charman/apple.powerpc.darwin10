"""Static source audit for Apple's unchanged openmpi-8 PowerPC path."""
import json,subprocess,tarfile,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/openmpi-8"
RR="src/releases/10.6.8/openmpi-8"
TREE="3ec8d360ea2bff2392e8d47d4b7ce2a728a5ff2b"
MANIFEST=ROOT/"patches/openmpi-8-ppc-source-audit.json"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

def member(tf,suffix):
    name=next(n for n in tf.getnames() if n.endswith(suffix))
    return tf.extractfile(name).read().decode("latin-1")

class OpenMPI8PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_apple_buildfat_explicitly_handles_ppc_and_ppc64(self):
        s=(ROOT/AR/"buildfat.sh").read_text(encoding="latin-1")
        self.assertIn("for arch in $RC_ARCHS",s)
        self.assertIn('ppc)',s)
        self.assertIn('host_arch="powerpc-apple-darwin"',s)
        self.assertIn('ppc64)',s)
        self.assertIn('host_arch="powerpc64-apple-darwin"',s)
        self.assertIn("-arch $arch",s)
        self.assertIn("CFLAGS=",s)
        self.assertIn("CXXFLAGS=",s)
        self.assertIn("OBJCFLAGS=",s)
        self.assertIn("lipo -create",s)
        self.assertIn('echo "#ifdef __ppc__"',s)
        self.assertIn('echo "#ifdef __ppc64__"',s)

    def test_packaged_source_has_powerpc_darwin_atomics_and_endian_support(self):
        with tarfile.open(str(ROOT/AR/"openmpi-1.2.8.tar.bz2"),"r:bz2") as tf:
            arch=member(tf,"/opal/include/opal/sys/architecture.h")
            types=member(tf,"/opal/include/opal/types.h")
            asm=member(tf,"/opal/asm/asm-data.txt")
            atomic=member(tf,"/opal/include/opal/sys/powerpc/atomic.h")
        self.assertIn("#define OMPI_POWERPC32",arch)
        self.assertIn("#define OMPI_POWERPC64",arch)
        self.assertIn("#define OMPI_DARWIN",arch)
        self.assertIn("powerpc32-osx",asm)
        self.assertIn("powerpc64-osx",asm)
        self.assertIn("OMPI_POWERPC64",atomic)
        self.assertIn("WORDS_BIGENDIAN",types)
        self.assertIn("opal_swap_bytes8",types)

    def test_pinned_blobs_and_manifest(self):
        expected={
          "Makefile":"6cb235e3f4b57187eac8da4cf5717356300bf944",
          "buildfat.sh":"55fbd92ad44f463ab50d18b16cb7b41e83e23933",
          "openmpi-1.2.8.tar.bz2":"aab3a1d125ea42e8488d7e515b2b186a956edd6b",
          "files/Makefile.in.diff":"bb30d9a180d687a655ce8ad22d02d4538a93eb25",
          "files/romio-suspend.diff":"4fbd42ebd12710cb2d4887d48ce41e1fab981c9f",
          "files/xgrid.diff":"cacca6907b3649156dbb8e9323b09d1d1c336617"
        }
        for path,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+path),sha,path)
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["powerpc64_osx_atomics"])
        self.assertTrue(m["architecture_review"]["explicit_big_endian_support"])

if __name__=="__main__":
    unittest.main()
