"""Static source audit for Apple's unchanged NASM Snow product path."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; AR="src/powerpc/nasm-13"; RR="src/releases/10.6.8/nasm-13"; TREE="b9258b0bfa05f43364bb9ab43162ad13b12b9062"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
class Nasm13PPCAudit(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR),TREE); self.assertEqual(g("rev-parse","HEAD:"+RR),TREE); self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
 def test_per_arch_apple_wrapper(self):
  s=(ROOT/AR/"GNUSource.make").read_text(encoding="latin-1"); self.assertIn("for arch in $(RC_ARCHS)",s); self.assertIn("s/ppc/powerpc/",s); self.assertIn('CC="$(CC) -arch $$arch"',s); self.assertIn("./merge-lipo",s)
 def test_installed_target_excludes_optional_rdoff_tools(self):
  top=(ROOT/AR/"Makefile").read_text(encoding="latin-1"); m=(ROOT/AR/"nasm/Makefile.in").read_text(encoding="latin-1")
  self.assertIn("Install_Target = install_everything",top)
  self.assertIn("install_everything: everything install install_doc",m)
  self.assertIn("install: nasm$(X) ndisasm$(X)",m)
  self.assertIn("rdf_install install_rdf:",m)
  line=next(x for x in m.splitlines() if x.startswith("install_everything:")); self.assertNotIn("install_rdf",line)
 def test_main_output_packs_little_endian_explicitly(self):
  h=(ROOT/AR/"nasm/nasmlib.h").read_text(encoding="latin-1"); r=(ROOT/AR/"nasm/output/outrdf2.c").read_text(encoding="latin-1")
  self.assertIn("#define WRITESHORT(p,v)",h); self.assertIn("WRITECHAR(p,(v) >> 8)",h)
  self.assertIn("#define WRITELONG(p,v)",h); self.assertIn("WRITECHAR(p,(v) >> 24)",h)
  self.assertIn("WRITELONG(b, r->offset);",r); self.assertIn("WRITESHORT(b, r->refseg);",r)
 def test_upstream_documents_big_endian_host_support(self):
  c=(ROOT/AR/"nasm/CHANGES").read_text(encoding="latin-1"); d=(ROOT/AR/"nasm/doc/internal.doc").read_text(encoding="latin-1")
  self.assertIn('Fix for "DB" when NASM is running on a bigendian machine.',c)
  self.assertIn("we do not assume",d); self.assertIn("little-endianness",d); self.assertIn("cross-assembler for x86 platforms",d)
 def test_manifest_scopes_optional_rdoff_helpers(self):
  m=json.loads((ROOT/"patches/nasm-13-ppc-source-audit.json").read_text()); self.assertEqual(m["mutation"],"none")
  self.assertTrue(m["architecture_review"]["rdoff_install_separate"]); self.assertFalse(m["architecture_review"]["optional_rdoff_helpers_independently_ppc_accepted"])
if __name__=="__main__": unittest.main()
