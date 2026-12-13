"""Guard legacy toolchain superproject resolution."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/"patches/legacy-toolchain-superproject-resolution.json"
PINS={"gcc_42":"66185afbee375a97f36b0ece7ec8abaeab32be3e","gcc_legacy":"04d81aa90e858915000ee07ed0c72fc356651191","gcc_os":"236bdb04fb6b01878e8be35cf6cf548d1bbb5a5d","gcc_os_35":"122c5c1eb4e41fcb7032ce80947f7495ca286604","gccfast":"7630a257173cb1e7917db231137a88757e3bbb0f","gdbforcw":"c5624a546da0af71c4a7cc5bb0511dac40a26e5d","libstdcxx_SUPanWheat":"3f7ed12de4348a6c00c25c9d88276af031857e7c","old_ncurses":"3a90ccf1022af4dafe622856e582612a0a356138"}
def git(*a): return subprocess.check_output(["git",*a],cwd=str(ROOT),text=True).strip()
class T(unittest.TestCase):
 def test_pins(self):
  for n,c in PINS.items(): self.assertEqual(git("rev-parse","HEAD:src/apple-darwin-10.6.8/"+n),c)
 def test_snow_toolchain_selection(self):
  r=json.loads((ROOT/"source-releases/10.6.8.json").read_text()); t={p["project"]:p["tag"] for p in r["projects"]}
  self.assertEqual(t["gcc"],"gcc-5646"); self.assertEqual(t["llvmgcc42"],"llvmgcc42-2118"); self.assertEqual(t["gdb"],"gdb-1344"); self.assertEqual(t["libstdcxx"],"libstdcxx-39"); self.assertEqual(t["libstdcxx_40"],"libstdcxx_40-5"); self.assertEqual(t["ncurses"],"ncurses-27")
 def test_leopard_only_toolchain_members_drop_in_snow(self):
  l=json.loads((ROOT/"source-releases/10.5.8.json").read_text()); s=json.loads((ROOT/"source-releases/10.6.json").read_text()); lp={p["project"] for p in l["projects"]}; sp={p["project"] for p in s["projects"]}
  for n in ("gcc_42","gcc_os","gccfast","gdbforcw","libstdcxx_SUPanWheat"): self.assertIn(n,lp); self.assertNotIn(n,sp)
 def test_current_gcc_generations_are_421(self):
  self.assertEqual((ROOT/"src/powerpc/gcc-5646/gcc/BASE-VER").read_text().strip(),"4.2.1"); self.assertEqual((ROOT/"src/powerpc/llvmgcc42-2118/gcc/BASE-VER").read_text().strip(),"4.2.1")
 def test_supanwheat_is_retained_inside_current_libstdcxx(self):
  m=(ROOT/"src/powerpc/libstdcxx-39/Makefile").read_text(); self.assertIn("ifeq ($(RC_ProjectName),libstdcxx_SUPanWheat)",m); self.assertIn("MACOSX_DEPLOYMENT_TARGET=10.3",m)
 def test_ncurses_generation_and_abi(self):
  m=(ROOT/"src/powerpc/ncurses-27/Makefile").read_text(); self.assertIn("ProjectVersion    = 5.7",m); self.assertIn("ABIVersion        = 5.4",m)
 def test_no_old_generation_promoted(self):
  m=json.loads(MANIFEST.read_text())
  for x in m["mappings"].values(): self.assertFalse((ROOT/"src/powerpc"/x["old_tag"]).exists())
if __name__=="__main__": unittest.main()
