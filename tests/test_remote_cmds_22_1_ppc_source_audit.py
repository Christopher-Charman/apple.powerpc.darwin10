"""Static source audit for Apple's unchanged remote_cmds-22.1 PowerPC path."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/remote_cmds-22.1"
RR="src/releases/10.6.8/remote_cmds-22.1"
TREE="10972a0969487777d7e7cd2e1a5019b605e533f1"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
class RemoteCmds221PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
    def test_build_path_has_no_cpu_arch_narrowing(self):
        s=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("TARGET_OS_EMBEDDED",s)
        self.assertIn("BSDCommon.make",s)
        self.assertNotIn("VALID_ARCHS",s)
        self.assertNotIn("ARCHS =",s)
    def test_network_protocols_convert_byte_order(self):
        timed=(ROOT/AR/"timed.tproj/timed.tproj/byteorder.c").read_text(encoding="latin-1")
        rwhod=(ROOT/AR/"rwhod.tproj/rwhod.c").read_text(encoding="latin-1")
        talkd=(ROOT/AR/"talkd.tproj/process.c").read_text(encoding="latin-1")
        tftp=(ROOT/AR/"tftp.tproj/tftp.c").read_text(encoding="latin-1")
        for token in ("htons","htonl","ntohs","ntohl"):
            self.assertIn(token,timed)
        self.assertIn("ntohl(wd.wd_sendtime)",rwhod)
        self.assertIn("mp->id_num = ntohl(mp->id_num)",talkd)
        self.assertIn("htons((u_short)DATA)",tftp)
        self.assertIn("ntohs(ap->th_opcode)",tftp)
    def test_no_cpu_source_selector(self):
        for needle in ("__i386__","__x86_64__","__ppc__","__ppc64__"):
            p=subprocess.Popen(["git","grep","-n","-F",needle,"HEAD","--",AR],cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,universal_newlines=True)
            out,_=p.communicate(); self.assertEqual(p.returncode,1,out)
    def test_manifest(self):
        m=json.loads((ROOT/"patches/remote_cmds-22.1-ppc-source-audit.json").read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(len(m["upstream_changed_files"]),3)
        self.assertTrue(m["architecture_review"]["explicit_network_byte_order"])
        self.assertTrue(m["architecture_review"]["final_delta_cpu_neutral"])
if __name__=="__main__": unittest.main()
