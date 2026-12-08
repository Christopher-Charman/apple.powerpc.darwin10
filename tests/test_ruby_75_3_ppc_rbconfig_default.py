"""Regression audit for Ruby 1.8.7 Snow PowerPC extension architecture defaults."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/ruby-75.3"
RR="src/releases/10.6.8/ruby-75.3"
RELEASE_TREE="7707805b938e501ac3c45ba72e77b5cd65ddc2c3"
WORKING_TREE="0ca82e65e4988ae50faf7eb9dbcd596545b4e12c"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class Ruby753PPCRbconfigDefault(unittest.TestCase):
    def test_exact_component_delta(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),RELEASE_TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),WORKING_TREE)
        self.assertEqual(
            g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),
            "patches/rbconfig.diff"
        )

    def test_snow_pristine_fallback_is_intel_only(self):
        s=(ROOT/RR/"patches/rbconfig.diff").read_text(encoding="latin-1")
        self.assertIn("'-arch i386 -arch x86_64'",s)

    def test_powerpc_fallback_preserves_override_precedence(self):
        s=(ROOT/AR/"patches/rbconfig.diff").read_text(encoding="latin-1")
        self.assertIn("if e = ENV['ARCHFLAGS']",s)
        self.assertIn("elsif e = ENV['RC_ARCHS']",s)
        self.assertIn('e.split.map { |a| "-arch #{a}" }.join(\' \')',s)
        self.assertIn("'-arch ppc'",s)
        self.assertNotIn("'-arch i386 -arch x86_64'",s)

    def test_snow_ruby_policy_still_contains_powerpc(self):
        plist=(ROOT/AR/"ruby.plist").read_text(encoding="latin-1")
        self.assertIn("i386, ppc, x86_64 and ppc64",plist)
        self.assertIn("i386 and ppc",plist)
        tk=(ROOT/AR/"patches/ext_tk_extconf.rb.diff").read_text(encoding="latin-1")
        self.assertIn("ppc64|x86_64",tk)

    def test_target_endian_logic_is_architecture_sensitive(self):
        s=(ROOT/AR/"ruby/defines.h").read_text(encoding="latin-1")
        self.assertIn("__BIG_ENDIAN__",s)
        self.assertIn("__LITTLE_ENDIAN__",s)
        self.assertIn("WORDS_BIGENDIAN",s)

    def test_manifest(self):
        m=json.loads((ROOT/"patches/ruby-75.3-ppc-rbconfig-default.json").read_text())
        self.assertEqual(m["mutation"],"restore-native-ppc-extension-default")
        self.assertEqual(m["architecture_review"]["default_archs"],["ppc"])
        self.assertTrue(m["architecture_review"]["ppc64_explicitly_selectable"])
        self.assertEqual(m["modified_files"],["patches/rbconfig.diff"])

if __name__=="__main__":
    unittest.main()
