"""Guard TwistedWords/TwistedXish successor closure."""
import hashlib,json,subprocess,tarfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ARCHIVE=ROOT/"src/powerpc/Twisted-9/Twisted-8.2.0.tar.bz2"
MANIFEST=ROOT/"patches/twisted-superproject-successors.json"
EXPECTED={"TwistedWords":("05003880f401dd78216d3c9a631d2a48a10c2413","Twisted-8.2.0/twisted/words/"),"TwistedXish":("ad01d7a6ed407ae1a10b69bbb0dc8712b5278ac9","Twisted-8.2.0/twisted/words/xish/")}
def git(*a): return subprocess.check_output(["git",*a],cwd=str(ROOT),text=True).strip()
class T(unittest.TestCase):
 def test_pins_release(self):
  r=json.loads((ROOT/"source-releases/10.6.8.json").read_text()); tags={p["project"]:p["tag"] for p in r["projects"]}; self.assertEqual(tags["Twisted"],"Twisted-9")
  for n,(c,_) in EXPECTED.items(): self.assertEqual(git("rev-parse","HEAD:src/apple-darwin-10.6.8/"+n),c)
 def test_archive_identity(self): self.assertEqual(hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),"e0602bb05e31f6100b6f9ab35cfa93ab9f7a1c50a351a0ddfcd236a923bddfb0")
 def test_archive_members(self):
  with tarfile.open(ARCHIVE,"r:bz2") as t: names=t.getnames()
  self.assertGreaterEqual(sum(n == EXPECTED["TwistedWords"][1].rstrip("/") or n.startswith(EXPECTED["TwistedWords"][1]) for n in names),81); self.assertGreaterEqual(sum(n == EXPECTED["TwistedXish"][1].rstrip("/") or n.startswith(EXPECTED["TwistedXish"][1]) for n in names),8)
 def test_no_old_active(self):
  m=json.loads(MANIFEST.read_text())
  for x in m["mappings"].values(): self.assertFalse((ROOT/"src/powerpc"/x["old_tag"]).exists())
 def test_manifest(self): self.assertEqual(json.loads(MANIFEST.read_text())["acceptance"]["new_active_components"],0)
if __name__=="__main__": unittest.main()
