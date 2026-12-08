"""Static source/package audit for Apple's unchanged ruby_libxml-8 PowerPC path."""
import gzip,io,json,subprocess,tarfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/ruby_libxml-8"; RR="src/releases/10.6.8/ruby_libxml-8"
TREE="fbf9699b2bed0086385c897eaa64bf26ed8f8eea"
GEM=ROOT/AR/"gems/libxml-ruby-1.1.2.gem"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def gem_parts():
    with tarfile.open(GEM,"r:*") as outer:
        meta=gzip.decompress(outer.extractfile("metadata.gz").read()).decode("utf-8","replace")
        data=gzip.decompress(outer.extractfile("data.tar.gz").read())
    return meta,tarfile.open(fileobj=io.BytesIO(data),mode="r:*")
class RubyLibxml8PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/gems/libxml-ruby-1.1.2.gem"),"9ecc6589b5144a2531a96da612f31fd796bb4a3e")
    def test_wrapper_inherits_architecture(self):
        s=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("CoreOS/ReleaseControl/Common.make",s)
        self.assertIn("$(GEM) install",s)
        self.assertNotIn("VALID_ARCHS",s); self.assertNotIn("ARCHS =",s)
    def test_gem_extension_entrypoint_inherits_ruby_config(self):
        meta,inner=gem_parts()
        try:
            self.assertIn("platform: ruby",meta)
            self.assertIn("extensions: \n- ext/libxml/extconf.rb",meta)
            ext=inner.extractfile("ext/libxml/extconf.rb").read().decode("latin-1","replace")
            self.assertIn("require 'mkmf'",ext)
            self.assertIn("$CFLAGS = CONFIG['CFLAGS']",ext)
            self.assertIn("$LDFLAGS = CONFIG['LDFLAGS']",ext)
            self.assertIn("create_makefile('libxml_ruby')",ext)
            for token in ("ARCHFLAGS","RC_ARCHS","-arch i386","-arch x86_64","-arch ppc"):
                self.assertNotIn(token,ext)
        finally: inner.close()
    def test_historical_build_residue_is_inert(self):
        meta,inner=gem_parts()
        try:
            log=inner.extractfile("ext/libxml/build.log").read().decode("latin-1","replace")
            self.assertIn("No Rakefile found",log)
            ext=inner.extractfile("ext/libxml/extconf.rb").read().decode("latin-1","replace")
            executable,residue=ext.split("__END__",1)
            self.assertIn("create_makefile('libxml_ruby')",executable)
            self.assertNotIn("x86_64-linux",executable)
            self.assertIn("x86_64-linux",residue)
            extblock=meta[meta.index("extensions:"):meta.index("extra_rdoc_files:")]
            self.assertEqual(extblock.strip(),"extensions: \n- ext/libxml/extconf.rb")
        finally: inner.close()
    def test_native_source_has_no_cpu_or_endian_selector(self):
        _,inner=gem_parts()
        try:
            texts=[]
            for m in inner.getmembers():
                if m.isfile() and (m.name.endswith(".c") or m.name.endswith(".h") or m.name.endswith(".rb")):
                    texts.append(inner.extractfile(m).read().decode("latin-1","replace"))
            source="\n".join(texts)
            for needle in ("__i386__","__x86_64__","__ppc__","__ppc64__","WORDS_BIGENDIAN","__BIG_ENDIAN__","OSSwap"):
                self.assertNotIn(needle,source)
            self.assertIn("sizeof(",source)
            self.assertIn("#include <libxml/parser.h>",source)
        finally: inner.close()
    def test_accepted_dependency_pins(self):
        self.assertEqual(g("rev-parse","HEAD:src/powerpc/ruby-75.3/patches/rbconfig.diff"),"98eecb70273a689ec2f5854efe420f27ff599e61")
        self.assertEqual(g("rev-parse","HEAD:src/powerpc/libxml2-21.11.1"),"72340bc682b64623434ce3e69da19bc94712a3f2")
    def test_manifest(self):
        m=json.loads((ROOT/"patches/ruby_libxml-8-ppc-source-audit.json").read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["architecture_review"]["gem_platform"],"ruby")
        self.assertTrue(m["architecture_review"]["packaged_build_log_is_inert"])
        self.assertTrue(m["architecture_review"]["post_end_generated_makefile_is_inert"])
        self.assertTrue(m["architecture_review"]["executable_extconf_uses_active_ruby_config"])
        self.assertTrue(m["architecture_review"]["system_libxml2_dependency"])
if __name__=="__main__": unittest.main()
