"""Static source audit for Apple's unchanged notify-25.1 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/notify-25.1"
RR="src/releases/10.6.8/notify-25.1"
TREE="11e89af8448d664497294015b8f128878b16b4de"
BSDCOMMON="src/powerpc/CoreOSMakefiles-63/ReleaseControl/BSDCommon.make"
COMMON="src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make"
IMPLICIT="src/powerpc/CoreOSMakefiles-63/Standard/Implicit.make"
MANIFEST=ROOT/"patches/notify-25.1-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

class Notify251PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_blobs(self):
        expected={
          AR+"/Makefile":"5bad131397cd04f5c22162c3e20bf8c5c1e9290f",
          AR+"/notifyd.tproj/Makefile":"ca0544e722649a75e59498ab74f81ca4709b5766",
          AR+"/notifyutil.tproj/Makefile":"c31f3bcf515c0f8c55e148b2c0afba31565bb1e6",
          AR+"/notifyd.tproj/notify_proc.c":"ffce612bbb042c59b481fe3178c11868be23004a",
          BSDCOMMON:"03c21ffda1178da6bf729a5ccb5c371a16805f61",
          COMMON:"0c5fda20e757bd6ca92d9d7487a0356bd59dbcd8",
          IMPLICIT:"c89ad0514415ad0cdb6526633613d492ba72109d",
        }
        for p,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+p),sha,p)

    def test_bsdcommon_preserves_requested_architectures(self):
        top=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        daemon=(ROOT/AR/"notifyd.tproj/Makefile").read_text(encoding="latin-1")
        bsd=(ROOT/BSDCOMMON).read_text(encoding="latin-1")
        common=(ROOT/COMMON).read_text(encoding="latin-1")
        implicit=(ROOT/IMPLICIT).read_text(encoding="latin-1")
        self.assertIn("ReleaseControl/BSDCommon.make",top)
        self.assertIn('make recurse TARGET=$@ RC_ARCHS="$(RC_ARCHS)"',bsd)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)",common)
        self.assertIn("CC_Flags  = $(CC_Archs)",implicit)
        self.assertIn("Extra_MIG_Flags = -arch $(firstword $(RC_ARCHS))",daemon)

    def test_fixed_width_state_and_port_types(self):
        daemon=(ROOT/AR/"notifyd.tproj/daemon.c").read_text(encoding="latin-1")
        proc=(ROOT/AR/"notifyd.tproj/notify_proc.c").read_text(encoding="latin-1")
        util=(ROOT/AR/"notifyutil.tproj/notifyutil.c").read_text(encoding="latin-1")
        self.assertIn("uint64_t val64;",daemon)
        self.assertIn("uint64_t *state",proc)
        self.assertIn("uint64_t state",proc)
        self.assertIn("mach_port_t server",proc)
        self.assertIn("uint64_t state;",util)
        self.assertIn("tid = ntohl(tid);",util)

    def test_manifest_records_architecture_neutral_final_delta(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["upstream_changed_files"],["notifyd.tproj/notify_proc.c"])
        self.assertTrue(m["architecture_review"]["bsdcommon_forwards_rc_archs"])
        self.assertTrue(m["architecture_review"]["mig_uses_first_requested_rc_arch"])
        self.assertFalse(m["architecture_review"]["final_delta_changes_architecture_policy"])

if __name__=="__main__":
    unittest.main()
