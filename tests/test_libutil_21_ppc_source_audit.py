"""Static source audit for unchanged libutil-21 PowerPC paths."""
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libutil-21"
RR="src/releases/10.6.8/libutil-21"
TREE="0150d759b3132f58fbcc311af7f25af6fc80a50b"
M=ROOT/"patches/libutil-21-ppc-source-audit.json"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class LibUtilPPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_blobs(self):
        exp={
          "Makefile":"67173c8ab9ca461c02a084a3af60bc173c1a6819",
          "reexec_to_match_kernel.c":"a617c64378dba392c90d8b2a8340a905953c992a",
          "wipefs.cpp":"d5efc0558507ea1e7a359fa07b29c4805d4bc9dd",
          "ExtentManager.cpp":"74d54c6c6af107493f62ad41b54ea786bfcd98e8",
          "mntopts.h":"7fc549da15ac3455b45aa83f6156abe2dd0e0508",
        }
        for p,sha in exp.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),sha,p)

    def test_architecture_flags_reach_compile_and_link(self):
        s=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertRegex(s,r"(?m)^CFLAGS\s*=.*\$\(RC_CFLAGS\)")
        self.assertRegex(s,r"(?m)^LDFLAGS\s*=\s*\$\(RC_CFLAGS\)")
        self.assertIn("$(CC) -c $(CPPFLAGS) $(CFLAGS)",s)
        self.assertIn("$(CPP) -c $(CPPFLAGS) $(CFLAGS)",s)
        self.assertIn("$(CC) -dynamiclib $(LDFLAGS)",s)

    def test_reexec_is_mach_cpu_type_generic(self):
        s=(ROOT/AR/"reexec_to_match_kernel.c").read_text(encoding="latin-1")
        self.assertIn("current_arch = hi.cpu_type;",s)
        self.assertIn("current_arch |= CPU_ARCH_ABI64;",s)
        self.assertIn("posix_spawnattr_setbinpref_np(&attr, 1, &cputype, &copied)",s)
        self.assertNotRegex(s,r"CPU_TYPE_(I386|X86|X86_64)")

    def test_storage_widths_are_explicit(self):
        w=(ROOT/AR/"wipefs.cpp").read_text(encoding="latin-1")
        e=(ROOT/AR/"ExtentManager.cpp").read_text(encoding="latin-1")
        self.assertIn("uint64_t numBlocks = 0;",w)
        self.assertIn("uint32_t nativeBlockSize = 0;",w)
        self.assertIn("off_t totalSizeInBytes = 0;",w)
        self.assertIn("ExtentManager::Init(uint32_t theBlockSize, uint32_t theNativeBlockSize, off_t theTotalBytes)",e)

    def test_manifest_and_snow_delta(self):
        m=json.loads(M.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["upstream_delta"]["files"],["mntopts.h"])
        self.assertTrue(m["upstream_delta"]["architecture_neutral"])

if __name__=="__main__":
    unittest.main()
