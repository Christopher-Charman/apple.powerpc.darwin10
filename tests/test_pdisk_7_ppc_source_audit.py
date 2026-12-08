"""Static source audit for pdisk-7."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/pdisk-7"; RR="src/releases/10.6.8/pdisk-7"; TREE="e3d3fc41c546d7bcca3840b248e3a1bbfb7fb140"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
class Pdisk7PPCAudit(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR),TREE); self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
 def test_endian_conversion(self):
  c=(ROOT/AR/"convert.c").read_text(encoding="latin-1"); h=(ROOT/AR/"bitfield.h").read_text(encoding="latin-1")
  self.assertIn("#include <machine/endian.h>",c); self.assertGreaterEqual(c.count("#if BYTE_ORDER == LITTLE_ENDIAN"),3); self.assertIn("Big endian machines",h); self.assertIn("little endian machines",h)
 def test_powerpc_intent_and_xcode_boundary(self):
  p=(ROOT/AR/"pdisk.h").read_text(encoding="latin-1"); x=(ROOT/AR/"pdisk.xcodeproj/project.pbxproj").read_text(encoding="latin-1")
  self.assertIn('BOOT_PARTITION_PROCESS_ID\t"powerpc"',p); self.assertNotIn("VALID_ARCHS",x); self.assertNotIn("ARCHS =",x)
 def test_manifest(self):
  m=json.loads((ROOT/"patches/pdisk-7-ppc-source-audit.json").read_text()); self.assertEqual(m["mutation"],"none"); self.assertTrue(m["architecture_review"]["little_endian_conversion_guard"])
if __name__=="__main__": unittest.main()
