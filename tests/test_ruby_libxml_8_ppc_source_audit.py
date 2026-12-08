"""Static source audit for ruby_libxml-8 on the restored Snow PowerPC Ruby policy."""
import io,json,subprocess,tarfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/ruby_libxml-8"
RR="src/releases/10.6.8/ruby_libxml-8"
TREE="fbf9699b2bed0086385c897eaa64bf26ed8f8eea"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

def gem_member(path,suffix):
    with tarfile.open(str(path),"r:") as gem:
        data=gem.extractfile("data.tar.gz").read()
    with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz") as tf:
        name=next(n for n in tf.getnames() if n.endswith(suffix.lstrip('/')))
        return tf.extractfile(name).read().decode("latin-1")

class RubyLibxml8PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_wrapper_uses_system_gem_without_arch_override(self):
        s=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("CoreOS/ReleaseControl/Common.make",s)
        self.assertIn("GEM = /usr/bin/gem",s)
        self.assertIn("$(GEM) install",s)
        self.assertNotIn("ARCHFLAGS",s)
        self.assertNotIn("VALID_ARCHS",s)

    def test_extconf_inherits_ruby_config_flags(self):
        s=gem_member(ROOT/AR/"gems/libxml-ruby-1.1.2.gem","ext/libxml/extconf.rb")
        self.assertIn("require 'rbconfig'",s)
        self.assertIn("require 'mkmf'",s)
        self.assertIn("$CFLAGS = CONFIG['CFLAGS']",s)
        self.assertIn("$LDFLAGS = CONFIG['LDFLAGS']",s)
        self.assertIn("xml2-config",s)
        for token in ("ARCHFLAGS","RC_ARCHS","-arch i386","-arch x86_64"):
            self.assertNotIn(token,s)

    def test_ruby_dependency_has_ppc_default(self):
        rb=(ROOT/"src/powerpc/ruby-75.3/patches/rbconfig.diff").read_text(encoding="latin-1")
        self.assertIn("if e = ENV['ARCHFLAGS']",rb)
        self.assertIn("elsif e = ENV['RC_ARCHS']",rb)
        self.assertIn("'-arch ppc'",rb)
        self.assertNotIn("'-arch i386 -arch x86_64'",rb)

    def test_manifest(self):
        m=json.loads((ROOT/"patches/ruby_libxml-8-ppc-source-audit.json").read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["depends_on"]["component"],"ruby-75.3")
        self.assertTrue(m["architecture_review"]["ruby_config_cflags_inherited"])
        self.assertTrue(m["architecture_review"]["ruby_config_ldflags_inherited"])

if __name__=="__main__":
    unittest.main()
