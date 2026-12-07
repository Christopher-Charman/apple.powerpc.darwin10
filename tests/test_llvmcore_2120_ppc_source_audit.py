"""Static source audit for Apple's unchanged llvmCore-2120 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/llvmCore-2120"
RR="src/releases/10.6.8/llvmCore-2120"
TREE="5518b8dbe1bb7b1582cc478b6b576577dfa0e950"
MANIFEST=ROOT/"patches/llvmCore-2120-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

class LLVMCore2120PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_blobs(self):
        expected={
          "GNUmakefile":"6e5131254cb0ee999c6797d91f83d19122ebe177",
          "autoconf/configure.ac":"9847b44a1834033dc1ad8b3c001e034cc5072f87",
          "lib/Target/PowerPC/Makefile":"db688970e9e7169fc02b62ac92efde7789c743c2",
          "lib/CodeGen/SelectionDAG/LegalizeVectorTypes.cpp":"6174edb8b212fc6b9c26e02d3569551aa8f45f49",
          "lib/Transforms/Scalar/InstructionCombining.cpp":"43b8b27cbc69130c46fab9e6f977c825f531a35b",
        }
        for path,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+path),sha,path)
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+path),sha,path)

    def test_apple_wrapper_selects_ppc(self):
        s=(ROOT/AR/"GNUmakefile").read_text(encoding="latin-1")
        self.assertIn("RC_ARCHS := ppc i386",s)
        self.assertIn("HOSTS = $(RC_ARCHS)",s)
        self.assertIn("TARGETS=ppc",s)
        self.assertIn('$(SRC)/build_llvm "$(RC_ARCHS)" "$(TARGETS)"',s)

    def test_configure_registers_powerpc(self):
        s=(ROOT/AR/"autoconf/configure.ac").read_text(encoding="latin-1")
        self.assertIn('powerpc*-*)             llvm_cv_target_arch="PowerPC"',s)
        self.assertIn('PowerPC) AC_SUBST(TARGET_HAS_JIT,1)',s)
        self.assertIn('PowerPC) TARGETS_TO_BUILD="PowerPC"',s)
        self.assertIn('powerpc) TARGETS_TO_BUILD="PowerPC $TARGETS_TO_BUILD"',s)

    def test_powerpc_backend_is_present(self):
        s=(ROOT/AR/"lib/Target/PowerPC/Makefile").read_text(encoding="latin-1")
        self.assertIn("LIBRARYNAME = LLVMPowerPCCodeGen",s)
        self.assertIn("TARGET = PPC",s)

    def test_manifest_records_reviewed_upstream_delta(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["upstream_commit_count"],1)
        self.assertEqual(len(m["upstream_changed_files"]),8)
        self.assertFalse(m["architecture_review"]["ppc_target_path_removed_by_2120_delta"])
        self.assertTrue(m["architecture_review"]["powerpc_jit_enabled"])

if __name__=="__main__":
    unittest.main()
