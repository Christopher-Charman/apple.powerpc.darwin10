"""Static source audit for Apple's unchanged netinfo-382 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/netinfo-382"
RR="src/releases/10.6.8/netinfo-382"
TREE="97135a93e5058f19427b31f1ae01937c9e849086"
PB="src/powerpc/pb_makefiles-1001/common.make"
MANIFEST=ROOT/"patches/netinfo-382-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

class Netinfo382PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_blobs(self):
        expected={
          AR+"/Makefile":"310f185fbb06cce3eeca6a1d2b62be87a8537b6b",
          AR+"/common/Makefile":"a24260c3d86625ae72f546af1bd42185019e135c",
          AR+"/common/dsdata.c":"b509ec7d7d916189754f75d7d79dab6db09af4ea",
          AR+"/common/dsstore.c":"99294f99bc36b24dba6d0953fb115ffd033e14f3",
          PB:"e5cbcb6580f190ba879a976fc8681dca066bad8a",
        }
        for p,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+p),sha,p)

    def test_project_builder_makefiles_preserve_rc_archs(self):
        top=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        common=(ROOT/AR/"common/Makefile").read_text(encoding="latin-1")
        pb=(ROOT/PB).read_text(encoding="latin-1")
        self.assertIn("$(MAKEFILEPATH)/pb_makefiles",top)
        self.assertIn("$(MAKEFILEPATH)/pb_makefiles",common)
        self.assertIn("ifndef RC_ARCHS",pb)
        self.assertIn("RC_ARCHS = $(ARCH)",pb)
        self.assertIn("TARGET_ARCHS = $(RC_ARCHS)",pb)
        self.assertIn("ADJUSTED_TARGET_ARCHS",pb)

    def test_data_layer_has_explicit_big_endian_and_network_order_paths(self):
        data=(ROOT/AR/"common/dsdata.c").read_text(encoding="latin-1")
        store=(ROOT/AR/"common/dsstore.c").read_text(encoding="latin-1")
        self.assertIn("#ifdef __BIG_ENDIAN__",data)
        self.assertIn("htonl",data)
        self.assertIn("ntohl",data)
        self.assertIn("htons",data)
        self.assertIn("ntohs",data)
        self.assertIn("htonl(e->dsid)",store)
        self.assertIn("ntohl(e.dsid)",store)

    def test_manifest_classifies_no_mutation(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["rc_archs_to_target_archs"])
        self.assertFalse(m["architecture_review"]["intel_only_override"])
        self.assertTrue(m["architecture_review"]["explicit_big_endian_data_paths"])

if __name__=="__main__":
    unittest.main()
