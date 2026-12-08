"""Regression guard for Ruby 1.8 native-extension architecture defaults on PowerPC Snow."""
import json,subprocess,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/ruby-75.3"
RR="src/releases/10.6.8/ruby-75.3"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class Ruby753PPCExtensionDefault(unittest.TestCase):
    def test_pristine_release_remains_untouched(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),"7707805b938e501ac3c45ba72e77b5cd65ddc2c3")
        release=(ROOT/RR/"patches/rbconfig.diff").read_text(encoding="latin-1")
        self.assertIn("'-arch i386 -arch x86_64'",release)
        self.assertNotIn("'-arch ppc -arch i386'",release)

    def test_working_source_restores_ppc_default_only(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),"461d7b1c18a3c48281f842061d946a5befcd75b0")
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"patches/rbconfig.diff")
        active=(ROOT/AR/"patches/rbconfig.diff").read_text(encoding="latin-1")
        self.assertIn("if e = ENV['ARCHFLAGS']",active)
        self.assertIn("elsif e = ENV['RC_ARCHS']",active)
        self.assertIn("'-arch ppc -arch i386'",active)
        self.assertNotIn("'-arch i386 -arch x86_64'",active)

    def test_snow_architecture_policy_stays_intact(self):
        make=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        plist=(ROOT/AR/"ruby.plist").read_text(encoding="latin-1")
        tk=(ROOT/AR/"patches/ext_tk_extconf.rb.diff").read_text(encoding="latin-1")
        self.assertIn("(ppc|ppc64|i386|x86_64)",make)
        self.assertIn("4-way fat (i386, ppc, x86_64 and ppc64)",plist)
        self.assertIn("2-way fat (i386 and ppc)",plist)
        self.assertIn("ppc64|x86_64",tk)

    def test_exact_patch_record(self):
        p=(ROOT/"patches/ruby-75.3-ppc-extension-arch-default.patch").read_text()
        self.assertIn("-+      '-arch i386 -arch x86_64'",p)
        self.assertIn("++      '-arch ppc -arch i386'",p)

    def test_manifest_pins_historical_and_active_evidence(self):
        m=json.loads((ROOT/"patches/ruby-75.3-ppc-extension-arch-default.json").read_text())
        self.assertEqual(m["pristine_rbconfig_blob"],"4ce607e660792e364690436998ef2fb2e0495437")
        self.assertEqual(m["active_rbconfig_blob"],"98eecb70273a689ec2f5854efe420f27ff599e61")
        self.assertEqual(m["historical_reference"]["rbconfig_blob"],"cd0949b798d349685c44b4a71960182fd7fffdb4")
        self.assertEqual(m["mutation"]["powerpc_default"],"-arch ppc -arch i386")
        self.assertEqual(m["snow_architecture_policy"]["ruby_cli"],["i386","ppc"])

if __name__=="__main__":
    unittest.main()
