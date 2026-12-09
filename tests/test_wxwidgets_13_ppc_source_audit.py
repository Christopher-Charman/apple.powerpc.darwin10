"""Static source-package audit for Apple's unchanged wxWidgets-13 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/wxWidgets-13"
RR = "src/releases/10.6.8/wxWidgets-13"
TREE = "91f0c4e39d1bccd4496e9df3c90a8d191304a86c"
MANIFEST = ROOT / "patches/wxWidgets-13-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"] + list(args), cwd=str(ROOT), universal_newlines=True).strip()

def release_tag(version):
    data=json.loads((ROOT/"source-releases"/(version+".json")).read_text())
    matches=[p for p in data["projects"] if p["project"]=="wxWidgets"]
    if len(matches)!=1:
        raise AssertionError("expected one wxWidgets entry in "+version)
    return matches[0]["tag"]

class WxWidgets13PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")
        self.assertEqual(len(g("ls-tree","-r","-t","HEAD:"+AR).splitlines()),17)
        self.assertEqual(len(g("ls-tree","-r","HEAD:"+AR).splitlines()),16)

    def test_wrapper_preserves_xbs_architecture_environment(self):
        wrapper=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        python=(ROOT/AR/"Makefile.wxPython").read_text(encoding="latin-1")
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/GNUSource.make",wrapper)
        self.assertIn('OGLEnvironment += CFLAGS="$(CFLAGS)"',wrapper)
        self.assertIn('OGLEnvironment += LDFLAGS="$(LDFLAGS)"',wrapper)
        self.assertIn("$(MAKE) -C $(BuildDirectory) $(Environment)",wrapper)
        self.assertIn("ENV = ARCHFLAGS='$(RC_CFLAGS)'",python)

    def test_apple_fix_layer_explicitly_handles_powerpc_width_and_endian(self):
        setup=(ROOT/AR/"fix/setup.h.ed").read_text(encoding="latin-1")
        platform=(ROOT/AR/"fix/platform.h.ed").read_text(encoding="latin-1")
        self.assertIn("#if defined(__ppc__) || defined(__ppc64__)",setup)
        self.assertIn("#elif defined(__i386__) || defined(__x86_64__)",setup)
        self.assertIn("#ifdef __BIG_ENDIAN__",setup)
        self.assertIn("#ifdef __LP64__",setup)
        self.assertIn("#define SIZEOF_VOID_P 8",setup)
        self.assertIn("#define SIZEOF_VOID_P 4",setup)
        self.assertIn("/defined(__ppc__)/s//& || defined(__ppc64__)/",platform)
        self.assertIn("/defined(__i386__)/s//& || defined(__x86_64__)/",platform)

    def test_bundled_archive_and_metadata_boundary_are_pinned(self):
        top=(ROOT/AR/"GNUmakefile").read_text(encoding="latin-1")
        plist=(ROOT/AR/"wxWidgets.plist").read_text(encoding="latin-1")
        self.assertIn("VERSION = 2.8.8.1",top)
        self.assertIn("TARBALL = $(NAMEVERS).tar.bz2",top)
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/wxPython-src-2.8.8.1.tar.bz2"),
                         "fcbccdef44f7ddd28d1602f676c39f40fd687873")
        self.assertIn("<string>2.8</string>",plist)
        m=json.loads(MANIFEST.read_text())
        self.assertEqual(m["wrapper_version"],"2.8.8.1")
        self.assertEqual(m["plist_open_source_version"],"2.8")

    def test_release_lineage(self):
        for v in ("10.5.1","10.5.2","10.5.3","10.5.4","10.5.5","10.5.6","10.5.7","10.5.8"):
            self.assertEqual(release_tag(v),"wxWidgets-11",v)
        for v in ("10.6","10.6.1","10.6.2","10.6.3","10.6.4","10.6.5","10.6.6","10.6.7","10.6.8"):
            self.assertEqual(release_tag(v),"wxWidgets-13",v)

    def test_manifest_records_unchanged_acceptance(self):
        m=json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["source_tree_sha"],TREE)
        self.assertTrue(m["architecture_review"]["ppc_and_ppc64_explicitly_recognized"])
        self.assertTrue(m["architecture_review"]["big_endian_selected_by_compiler_macro"])

if __name__=="__main__":
    unittest.main()
