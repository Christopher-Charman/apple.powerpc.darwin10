"""Static source/build audit for Apple's unchanged samba-235.7 PowerPC path."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/samba-235.7"; RR="src/releases/10.6.8/samba-235.7"
TREE="140f872f1aa72438787010dc5e25ff95a0dfbc1f"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def text(p): return (ROOT/AR/p).read_text(encoding="latin-1")
class Samba2357PPCAudit(unittest.TestCase):
    def test_exact_release_identity_and_pins(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
        pins={
          "Makefile":"74737c84cff918d9d46aee44f668fe1d7a2cc79f",
          "GNUSource.make":"bfc6c2624ff7a1e73726b122bc9af5d8a6c206a4",
          "config.site.leopard":"a08f63696d0406a41ffbb00ddefaa42088a457be",
          "patches/fix-wrong-arch-settings":"06190f726af4a984cb2eba401b05471b341785bf",
          "scripts/push-tree-to-server":"fe8bf1e8851c797b3531e2a682873a42544bbb26",
          "samba/source/include/byteorder.h":"0eef55730662e97ccb831de6bb37bad00caeee61",
          "samba/source/configure.in":"402cdc1719fe59901c572c73ddd843c5a931b0c1",
        }
        for p,sha in pins.items(): self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),sha,p)
    def test_canonical_build_is_rc_archs_driven_and_ppc_aware(self):
        mk=text("Makefile"); gnu=text("GNUSource.make")
        self.assertIn("include GNUSource.make",mk)
        self.assertIn("for arch in $(RC_ARCHS)",mk)
        self.assertIn('CC="$(CC) -arch $$arch"',gnu)
        self.assertIn("s/ppc/powerpc/",gnu)
        self.assertIn("--host=`echo $$arch | $(XLATE_ARCH)`-apple-darwin",gnu)
        self.assertIn("for arch in $(RC_ARCHS)",gnu)
        self.assertIn("merge-lipo",gnu)
    def test_intel_default_is_confined_to_developer_push_helper(self):
        helper=text("scripts/push-tree-to-server")
        self.assertIn('ARCHS=${ARCHS:-"-arch i386 -arch x86_64"}',helper)
        canonical="\n".join(text(p) for p in ("Makefile","GNUSource.make","make.common","make.local"))
        self.assertNotIn("push-tree-to-server",canonical)
        self.assertNotIn('-arch i386 -arch x86_64',canonical)
    def test_generic_byteorder_path_covers_powerpc(self):
        b=text("samba/source/include/byteorder.h")
        self.assertIn("#ifdef __i386__",b)
        self.assertIn("#define CAREFUL_ALIGNMENT 0",b)
        self.assertIn("#define CAREFUL_ALIGNMENT 1",b)
        self.assertIn("#define SVAL(buf,pos) (PVAL(buf,pos)|PVAL(buf,(pos)+1)<<8)",b)
        self.assertIn("#define IVAL(buf,pos) (SVAL(buf,pos)|SVAL(buf,(pos)+2)<<16)",b)
        self.assertIn("#define SREV(x)",b)
        self.assertIn("#define IREV(x)",b)
        self.assertNotIn("__ppc__",b)
    def test_configure_probes_endian_and_width_per_arch(self):
        c=text("samba/source/configure.in")
        for needle in ("AC_CHECK_SIZEOF(int,cross)","AC_CHECK_SIZEOF(long,cross)","AC_CHECK_SIZEOF(long long,cross)","AC_C_BIGENDIAN","*darwin*)"):
            self.assertIn(needle,c)
        site=text("config.site.leopard").lower()
        for token in ("i386","x86_64","powerpc","ppc"):
            self.assertNotIn(token,site)
    def test_linux_powerpc_quota_branch_is_not_darwin_path(self):
        linux=text("samba/source/lib/sysquotas_linux.c")
        xfs=text("samba/source/lib/sysquotas_xfs.c")
        self.assertIn("#ifdef HAVE_QUOTACTL_LINUX",linux)
        self.assertIn('#include "samba_linux_quota.h"',linux)
        self.assertIn("#ifdef HAVE_LINUX_XFS_QUOTAS",xfs)
        self.assertIn('#include "samba_linux_quota.h"',xfs)
        self.assertNotIn("samba_linux_quota.h",text("samba/source/configure.in"))
    def test_arch_named_patch_is_remote_client_classification_not_cpu_flags(self):
        p=text("patches/fix-wrong-arch-settings")
        self.assertIn("RA_CIFSFS",p)
        self.assertIn("RA_SAMBA",p)
        self.assertIn("CAP_UNIX",p)
        self.assertNotIn("-arch ",p)
        series=text("patches/series")
        self.assertIn("fix-wrong-arch-settings -p0",series)
        self.assertIn("libiconv-cross-compile -p0",series)
        self.assertIn("configure-add-darwin-picflags -p0",series)
    def test_no_assembly_implementation(self):
        source=ROOT/AR/"samba"
        assembly=[p for p in source.rglob("*") if p.is_file() and p.suffix.lower() in (".s",".asm")]
        self.assertEqual(assembly,[])
    def test_manifest(self):
        m=json.loads((ROOT/"patches/samba-235.7-ppc-source-audit.json").read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["canonical_build_iterates_rc_archs"])
        self.assertEqual(m["architecture_review"]["ppc_configure_translation"],"ppc->powerpc")
        self.assertTrue(m["architecture_review"]["generic_non_i386_byteorder_path"])
        self.assertFalse(m["architecture_review"]["developer_push_script_intel_default_is_release_policy"])
if __name__=="__main__": unittest.main()
