"""Static source audit for Apple's unchanged lsof-42 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/lsof-42"
RR="src/releases/10.6.8/lsof-42"
TREE="5bab7e014fedc4cb729e9056f79ba52026b69afa"
MANIFEST=ROOT/"patches/lsof-42-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

class Lsof42PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_blobs(self):
        expected={
          "Makefile":"fbfdd30edea605252d0b8f0fb7aa21f3c0c9d86b",
          "lsof/Configure":"090a4c8b886edafaa7ed8079ffc7993863e4234e",
          "lsof/dialects/darwin/libproc/machine.h":"e0af8f73638e1259b0a56cb1d3dfe10f77aaa9f6",
          "lsof/dialects/darwin/libproc/dproc.c":"04e8cd6bfe966b298e47d98acecfd50cb78f0771",
        }
        for path,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+path),sha,path)
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+path),sha,path)

    def test_darwin10_configure_path(self):
        c=(ROOT/AR/"lsof/Configure").read_text(encoding="latin-1")
        m=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("10.*)",c)
        self.assertIn("LSOF_VERS=1000",c)
        self.assertIn("/^[ \t]*1000)/n",m)
        self.assertIn('LSOF_UNSUP=""',m)
        self.assertIn('LSOF_CC="$(CC)"',m)
        self.assertIn("-isysroot $(SDKROOT)",m)

    def test_powerpc_is_explicitly_supported_by_wrapper(self):
        m=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("Mac OS X 10.[56] for Intel and PowerPC systems",m)

    def test_manifest_records_narrow_upstream_delta(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["upstream_commit_count"],1)
        self.assertEqual(m["upstream_changed_files"],["Makefile"])
        self.assertFalse(m["architecture_review"]["delta_changes_darwin_implementation_source"])

if __name__=="__main__":
    unittest.main()
