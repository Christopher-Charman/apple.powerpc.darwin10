"""Static source audit for Apple's unchanged python23-18 PowerPC path."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/python23-18"
RR="src/releases/10.6.8/python23-18"
TREE="98751c8fcb45ef5272d18bc0a9ce21993985314d"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class Python2318PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_universal_build_keeps_xbs_architectures(self):
        gnu=(ROOT/AR/"GNUmakefile").read_text(encoding="latin-1")
        mk=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        fix=(ROOT/AR/"fix/Makefile.ed").read_text(encoding="latin-1")
        self.assertIn('remove the "-arch_only ppc" option',gnu)
        self.assertIn("ReleaseControl/GNUSource.make",mk)
        self.assertIn("s/$(CC)/& $(RC_CFLAGS)/",fix)

    def test_generated_config_is_slice_aware(self):
        s=(ROOT/AR/"fix/pyconfig.ed").read_text(encoding="latin-1")
        self.assertGreaterEqual(s.count("#ifdef __LP64__"),4)
        self.assertIn("#if __BIG_ENDIAN__",s)
        self.assertIn("#define WORDS_BIGENDIAN 1",s)
        self.assertIn("#define SIZEOF_VOID_P 8",s)
        self.assertIn("#define SIZEOF_VOID_P 4",s)

    def test_installed_config_does_not_pin_build_archs(self):
        s=(ROOT/AR/"fix/adjustSLF.ed").read_text(encoding="latin-1")
        self.assertIn("g/-arch [^ ]* */s///g",s)

    def test_manifest_and_pinned_blobs(self):
        expected={
          "GNUmakefile":"07d0fdf5641bf601351c4b0b566d50622ec64689",
          "Makefile":"b7b29ef8d557df310444bbce9e46e6492dfa419d",
          "Python-2.3.5.tar.bz2":"9291e2a0236590fe1dfb57a5f5bcd301951b6263",
          "fix/pyconfig.ed":"9afdacbf3795b82d58787aa683c88ae8f12295c7",
          "fix/Makefile.ed":"d859348b6e94712964116e0d765e66619ca57e2e",
          "fix/adjustSLF.ed":"886f7a6de7b654b0d2d2ca691ee15b432745f9ff",
          "fix/configure.ed":"2fbfa599de276379ec9daeff709468bc00b80741",
        }
        for path,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+path),sha,path)
        m=json.loads((ROOT/"patches/python23-18-ppc-source-audit.json").read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["lp64_sizes_per_slice"])
        self.assertTrue(m["architecture_review"]["big_endian_per_slice"])

if __name__=="__main__":
    unittest.main()
