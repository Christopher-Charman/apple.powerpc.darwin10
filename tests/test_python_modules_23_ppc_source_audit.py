"""Static source audit for Apple's unchanged python_modules-23 PowerPC path."""
import json,subprocess,tarfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/python_modules-23"
RR="src/releases/10.6.8/python_modules-23"
TREE="44da60d1ea9f06a7f7edbb923cdccdaad3bd7bd7"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

def member(tf,suffix):
    name=next(n for n in tf.getnames() if n.endswith(suffix))
    return tf.extractfile(name).read().decode("latin-1")

class PythonModules23PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_common_architecture_flags_and_python25_boundary(self):
        outer=(ROOT/AR/"GNUmakefile").read_text(encoding="latin-1")
        inc=(ROOT/AR/"Makefile.inc").read_text(encoding="latin-1")
        wrapper=(ROOT/AR/"make.pl").read_text(encoding="latin-1")
        self.assertIn("RC_CFLAGS = $(foreach A,$(RC_ARCHS),-arch $(A))",outer)
        self.assertIn("NO64 = 2.5",outer)
        self.assertIn('ARCHFLAGS="$(RC_CFLAGS)"',inc)
        self.assertIn("if(/64/)",wrapper)
        self.assertIn("push(@cflags, '-arch', $_)",wrapper)
        self.assertNotIn("if(/ppc/)",wrapper)

    def test_py2app_preserves_ppc_for_python25(self):
        p25=(ROOT/AR/"2.5/py2app/Makefile").read_text(encoding="latin-1")
        current=(ROOT/AR/"py2app/Makefile").read_text(encoding="latin-1")
        self.assertIn("ARCHFLAGS='$(RC_CFLAGS)'",p25)
        self.assertIn("ditto -arch ppc -arch i386",p25)
        self.assertIn("ARCHFLAGS='$(RC_CFLAGS)'",current)

    def test_numpy15_has_native_universal_ppc_endian_handling(self):
        with tarfile.open(str(ROOT/AR/"numpy/numpy-1.5.0b2.tar.gz"),"r:gz") as tf:
            private=member(tf,"/numpy/core/src/private/npy_config.h")
            public=member(tf,"/numpy/core/include/numpy/numpyconfig.h")
            cpu=member(tf,"/numpy/core/include/numpy/npy_cpu.h")
            endian=member(tf,"/numpy/core/include/numpy/npy_endian.h")
            fpmath=member(tf,"/numpy/core/src/private/npy_fpmath.h")
        for text in (private,public):
            self.assertIn("#ifdef __APPLE__",text)
            self.assertIn("#ifdef __LP64__",text)
        self.assertIn("defined(__ppc__)",cpu)
        self.assertIn("defined(__ppc64__)",cpu)
        self.assertIn("defined(NPY_CPU_PPC64)",endian)
        self.assertIn("NPY_BIG_ENDIAN",endian)
        self.assertIn("defined(NPY_CPU_PPC) || defined(NPY_CPU_PPC64)",fpmath)
        self.assertIn("HAVE_LDOUBLE_IEEE_DOUBLE_16_BYTES_BE",fpmath)

    def test_darwin_compiler_defines_exclusive_ppc_macros(self):
        s=(ROOT/"src/powerpc/llvmgcc42-2118/gcc/config/rs6000/darwin.h").read_text(encoding="latin-1")
        self.assertIn('if (!TARGET_64BIT) builtin_define ("__ppc__")',s)
        self.assertIn('if (TARGET_64BIT) builtin_define ("__ppc64__")',s)

    def test_manifest(self):
        m=json.loads((ROOT/"patches/python_modules-23-ppc-source-audit.json").read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["python25_ppc32_preserved"])
        self.assertTrue(m["architecture_review"]["numpy_apple_universal_sizes"])
        self.assertTrue(m["architecture_review"]["darwin_gcc_ppc_macros_exclusive"])

if __name__=="__main__":
    unittest.main()
