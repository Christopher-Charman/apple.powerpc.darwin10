"""Static source audit for perl-63."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/perl-63"; RR="src/releases/10.6.8/perl-63"; TREE="2db838eed17104dcc2098c66ac793a88bc442402"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
class Perl63PPCAudit(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR),TREE); self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
 def test_top_wrapper_propagates_archs(self):
  s=(ROOT/AR/"Makefile").read_text(encoding="latin-1"); self.assertIn("RC_CFLAGS = $(foreach A,$(RC_ARCHS),-arch $(A))",s); self.assertIn("RC_ARCHS='$(RC_ARCHS)'",s)
 def test_version_specific_arch_policy(self):
  a=(ROOT/AR/"5.10/GNUmakefile").read_text(encoding="latin-1"); b=(ROOT/AR/"5.8/GNUmakefile").read_text(encoding="latin-1")
  self.assertIn('split(" ", $$ENV{RC_ARCHS})',a); self.assertIn('grep(!/64$$/, split(" ", $$ENV{RC_ARCHS}))',b); self.assertIn("for i in ppc64 x86_64",b); self.assertIn("lipo",b)
 def test_legacy_config_still_knows_powerpc(self):
  s=(ROOT/AR/"5.8/fix/config.h.ed").read_text(encoding="latin-1"); self.assertIn("defined(__ppc__) || defined(__ppc64__)",s)
 def test_fat_archive_wrapper(self):
  s=(ROOT/AR/"ar.sh").read_text(encoding="latin-1"); self.assertIn("lipo -thin",s); self.assertIn("lipo -create",s); self.assertIn("Mach-O (fat file|universal binary)",s)
 def test_manifest(self):
  m=json.loads((ROOT/"patches/perl-63-ppc-source-audit.json").read_text()); self.assertEqual(m["mutation"],"none"); self.assertTrue(m["architecture_review"]["perl58_selective_32bit_compat"]); self.assertTrue(m["architecture_review"]["fat_archive_wrapper"])
if __name__=="__main__": unittest.main()
