"""Independent source audit for the accepted screen-19 PowerPC Xcode correction."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/screen-19"; RR="src/releases/10.6.8/screen-19"
RTREE="2dd45599d05549e3080f44113074e4c3a64f57d0"
ATREE="b26bebd0a577ca35cebc330116b95fe5cbea231c"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def a(p): return (ROOT/AR/p).read_text(encoding="latin-1")
def r(p): return (ROOT/RR/p).read_text(encoding="latin-1")
class Screen19PPCAudit(unittest.TestCase):
    def test_exact_tree_delta_is_only_xcode_project(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),RTREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),ATREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"screen.xcodeproj/project.pbxproj")
        self.assertEqual(g("rev-parse","HEAD:"+RR+"/screen.xcodeproj/project.pbxproj"),"d386d43897b3d76705aa70d7641a5f8fcc3fecfc")
        self.assertEqual(g("rev-parse","HEAD:"+AR+"/screen.xcodeproj/project.pbxproj"),"5118c4b030d688b5de1d362070da131fa60154ce")
    def test_existing_xcode_fix_is_exact_and_ppc_only(self):
        release=r("screen.xcodeproj/project.pbxproj")
        active=a("screen.xcodeproj/project.pbxproj")
        old='ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
        new="ARCHS = ppc;"
        self.assertEqual(release.count(old),1)
        self.assertEqual(active,release.replace(old,new))
        self.assertEqual(active.count(new),1)
        self.assertNotIn("ARCHS_STANDARD_32_64_BIT",active)
        for token in ("-arch i386","-arch x86_64","VALID_ARCHS"):
            self.assertNotIn(token,active)
    def test_non_project_source_is_pristine_and_cpu_neutral(self):
        for p,sha in {
          "screen/config.h":"0b946d7649e7efaba274f60201aab3f32d69e51d",
          "screen/configure.in":"34c9372d17fedebb34164da03e028861d87771a8",
          "screen/pty.c":"502535252c152caaa763f7c8e9a524e25f578bde",
          "screen/screen.c":"96a53eb318302877fd62b58bfdb7a92ec3b4534b",
          "screen/window.c":"d09f684be9a539af1643413f021e561a6d8fc820",
          "screen/tty.c":"688cf621b7009c1f8405d30a3a81dc2ae25f4480"
        }.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),sha,p)
            self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+p),sha,p)
        source="\n".join(p.read_text(encoding="latin-1",errors="replace") for p in (ROOT/AR/"screen").rglob("*") if p.is_file() and p.suffix in (".c",".h"))
        for token in ("__i386__","__x86_64__","__ppc__","__powerpc__"):
            self.assertNotIn(token,source)
    def test_darwin_and_pty_paths_are_present(self):
        self.assertIn("_CS_DARWIN_USER_TEMP_DIR",a("screen/screen.c"))
        win=a("screen/window.c")
        self.assertIn("#ifdef __APPLE__",win)
        self.assertIn("#ifdef RUN_LOGIN",win)
        self.assertIn('execve("/usr/bin/login"',win)
        cfg=a("screen/configure.in")
        for token in ("ptsname(0);grantpt(0);unlockpt(0)","AC_CHECK_FUNCS(openpty"):
            self.assertIn(token,cfg)
        self.assertIn("GCC_PREPROCESSOR_DEFINITIONS = RUN_LOGIN",a("screen.xcodeproj/project.pbxproj"))
    def test_network_byte_order_and_no_assembly(self):
        self.assertIn("htons(port)",a("screen/teln.c"))
        assembly=[p for p in (ROOT/AR/"screen").rglob("*") if p.is_file() and p.suffix.lower() in (".s",".asm")]
        self.assertEqual(assembly,[])
    def test_existing_patch_manifest_is_now_independently_reviewed(self):
        old=json.loads((ROOT/"patches/screen-19-ppc-release-arch.json").read_text())
        self.assertEqual(old["reviewer"],"independent source review complete")
        m=json.loads((ROOT/"patches/screen-19-ppc-source-audit.json").read_text())
        self.assertEqual(m["active_tree_sha"],ATREE)
        self.assertEqual(m["mutation"]["powerpc_selector"],"ARCHS = ppc;")
if __name__=="__main__": unittest.main()
