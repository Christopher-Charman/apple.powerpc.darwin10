"""Static source audit for Apple's unchanged netcat-7 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/netcat-7"
RR="src/releases/10.6.8/netcat-7"
TREE="b4ab9cece5ee845913a9ed97a0fb8732003fb3a2"
BSD="src/powerpc/CoreOSMakefiles-63/ReleaseControl/BSD.make"
COMMON="src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make"
MANIFEST=ROOT/"patches/netcat-7-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

class Netcat7PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_blobs(self):
        expected={
          AR+"/GNUmakefile":"b60eb5ae71accda1b72763b4ab8e2c4dea9e2f2f",
          AR+"/Makefile":"150f8295bde0f2b675863005cba8fdad28602e60",
          AR+"/netcat.c":"afec2d7c004ce01fd95c8251a8ef34710cd9ce94",
          AR+"/socks.c":"de61439400de41c4accfedbd3edb1cb7f4701430",
          BSD:"84f5007b3a982f2f9d149bf0e1c70df17dace0c0",
          COMMON:"0c5fda20e757bd6ca92d9d7487a0356bd59dbcd8",
        }
        for p,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+p),sha,p)

    def test_bsd_wrapper_propagates_rc_archs(self):
        gnu=(ROOT/AR/"GNUmakefile").read_text(encoding="latin-1")
        bsd=(ROOT/BSD).read_text(encoding="latin-1")
        common=(ROOT/COMMON).read_text(encoding="latin-1")
        self.assertIn("ReleaseControl/BSD.make",gnu)
        self.assertIn('Environment = ARCH_FLAGS="$(CC_Archs)"',bsd)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)",common)

    def test_component_has_no_cpu_selector(self):
        for needle in ("__i386__","__x86_64__","__ppc__","powerpc"):
            p=subprocess.Popen(
                ["git","grep","-n","-F",needle,"HEAD","--",AR],
                cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                universal_newlines=True)
            out,_=p.communicate()
            self.assertEqual(p.returncode,1,out)

    def test_network_ports_use_byte_order_conversion(self):
        main=(ROOT/AR/"netcat.c").read_text(encoding="latin-1")
        socks=(ROOT/AR/"socks.c").read_text(encoding="latin-1")
        self.assertIn("ntohs(atoi(portlist[i]))",main)
        self.assertIn("ntohs(serverport)",socks)

    def test_manifest_classifies_no_mutation(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["rc_archs_to_arch_flags"])
        self.assertFalse(m["architecture_review"]["component_arch_override"])
        self.assertTrue(m["architecture_review"]["network_byte_order_conversion"])

if __name__=="__main__":
    unittest.main()
