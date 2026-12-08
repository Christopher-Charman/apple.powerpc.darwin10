"""Static source/package audit for Apple's unchanged ruby_dnssd-6 PowerPC path."""
import gzip,io,json,subprocess,tarfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/ruby_dnssd-6"; RR="src/releases/10.6.8/ruby_dnssd-6"
TREE="f0f50f40f12f589be4c4bcfe1ed754ef919498dd"
GEM=ROOT/AR/"gems/dnssd-0.6.0.gem"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def gem_parts():
    with tarfile.open(GEM,"r:*") as outer:
        meta=gzip.decompress(outer.extractfile("metadata.gz").read()).decode("utf-8","replace")
        data=gzip.decompress(outer.extractfile("data.tar.gz").read())
    return meta,tarfile.open(fileobj=io.BytesIO(data),mode="r:*")
class RubyDnssd6PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/gems/dnssd-0.6.0.gem"),"e0402d30c157821724469da6510ffce13e8990b9")
    def test_release_wrapper_inherits_architecture(self):
        s=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("CoreOS/ReleaseControl/Common.make",s)
        self.assertIn("$(GEM) install",s)
        self.assertNotIn("VALID_ARCHS",s); self.assertNotIn("ARCHS =",s)
    def test_gem_rebuilds_native_extension_for_active_ruby(self):
        meta,inner=gem_parts()
        try:
            self.assertIn("platform: ruby",meta)
            self.assertIn("extensions: \n  - ext/extconf.rb",meta)
            ext=inner.extractfile("ext/extconf.rb").read().decode("utf-8","replace")
            self.assertIn('require "mkmf"',ext)
            self.assertIn('have_library( "mdns", "DNSServiceRefSockFD" )',ext)
            self.assertIn('have_header( "dns_sd.h" )',ext)
            self.assertIn('create_makefile("rdnssd")',ext)
        finally: inner.close()
    def test_extension_source_has_no_cpu_selector(self):
        _,inner=gem_parts()
        try:
            texts=[]
            for m in inner.getmembers():
                if m.isfile() and (m.name.endswith(".c") or m.name.endswith(".h") or m.name.endswith(".rb")):
                    texts.append(inner.extractfile(m).read().decode("latin-1","replace"))
            source="\n".join(texts)
            for needle in ("__i386__","__x86_64__","__ppc__","__ppc64__"):
                self.assertNotIn(needle,source)
            self.assertIn("size_t len",source)
            self.assertIn("DNSServiceRefSockFD",source)
        finally: inner.close()
    def test_active_ruby_dependency_has_ppc_default(self):
        p="src/powerpc/ruby-75.3/patches/rbconfig.diff"
        self.assertEqual(g("rev-parse","HEAD:"+p),"98eecb70273a689ec2f5854efe420f27ff599e61")
        s=(ROOT/p).read_text(encoding="latin-1")
        self.assertIn("'-arch ppc -arch i386'",s)
    def test_manifest(self):
        m=json.loads((ROOT/"patches/ruby_dnssd-6-ppc-source-audit.json").read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["architecture_review"]["gem_platform"],"ruby")
        self.assertTrue(m["architecture_review"]["mkmf_architecture_inheritance"])
        self.assertFalse(m["architecture_review"]["cpu_source_selectors"])
if __name__=="__main__": unittest.main()
