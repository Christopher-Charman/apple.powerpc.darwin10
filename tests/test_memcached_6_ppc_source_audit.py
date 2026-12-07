"""Static source audit for Apple's unchanged memcached-6 PowerPC path."""
import io,json,subprocess,tarfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/memcached-6"; RR="src/releases/10.6.8/memcached-6"
TREE="01e06bf543674c5e320a5ba4b595550a5cb3cc41"; M=ROOT/"patches/memcached-6-ppc-source-audit.json"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def member(tf,suffix):
    n=next(x for x in tf.getnames() if x.endswith(suffix)); return tf.extractfile(n).read().decode("latin-1")
class Memcached6PPCAudit(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("rev-parse","HEAD:"+AR),TREE); self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
    def test_pinned(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/Makefile"),"2daa5cc5841d5a322c29a9544f35824b71b7f4c4")
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/memcached-1.2.8.tar.gz"),"f7cd8680886cd54a0e8cc150a2579ec924144f48")
    def test_wrapper(self):
        s=(ROOT/AR/"Makefile").read_text(encoding="latin-1"); self.assertIn("CoreOS/ReleaseControl/GNUSource.make",s); self.assertNotIn("ARCHS =",s)
    def test_packaged_big_endian_path(self):
        with tarfile.open(str(ROOT/AR/"memcached-1.2.8.tar.gz"),"r:gz") as tf:
            c=member(tf,"/configure.ac"); a=member(tf,"/assoc.c"); guess=member(tf,"/config.guess"); sub=member(tf,"/config.sub")
        self.assertIn("AC_C_ENDIAN",c); self.assertIn("AC_DEFINE(ENDIAN_BIG",c); self.assertIn("AC_DEFINE(ENDIAN_LITTLE",c)
        self.assertIn("#if ENDIAN_BIG == 1",a); self.assertIn("# define HASH_BIG_ENDIAN 1",a); self.assertIn("#elif HASH_BIG_ENDIAN == 1",a)
        self.assertIn("UNAME_PROCESSOR=powerpc",guess); self.assertIn("powerpc | powerpc64",sub)
    def test_manifest(self):
        m=json.loads(M.read_text(encoding="utf-8")); self.assertEqual(m["mutation"],"none"); self.assertTrue(m["architecture_review"]["dedicated_big_endian_hash_path"])
if __name__=="__main__": unittest.main()
