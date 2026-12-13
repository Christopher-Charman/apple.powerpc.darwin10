"""Guard historical Apache superproject resolution."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/"patches/apache-superproject-stack-resolution.json"
PINS={"apache1":"c0127fe603c445877827001d6921cc192f87653f","apache2":"0d30040a128f8d482cbd3495756841dc071a681d","apache_mod_dav":"87b07ed12fabcd6f2c452452218fcf12a5cc66f3","apache_mod_perl1":"4c68063daf1b43b8a57a814d7f18e2624c337ec8","apache_mod_php4":"efe796f800e8e0733a570a11d1e43c8b4cca16c3","apache_mod_rendezvous_apple":"1911eecf71190162a400c79d1af1ef469cf55223","apache_mod_ssl":"7803620345742d9b890f63cf3bb603fcc657c50d"}
def git(*a): return subprocess.check_output(["git",*a],cwd=str(ROOT),text=True).strip()
class T(unittest.TestCase):
 def test_superproject_pins(self):
  for n,c in PINS.items(): self.assertEqual(git("rev-parse","HEAD:src/apple-darwin-10.6.8/"+n),c)
 def test_snow_release_stack(self):
  r=json.loads((ROOT/"source-releases/10.6.8.json").read_text()); tags={p["project"]:p["tag"] for p in r["projects"]}
  self.assertEqual(tags["apache"],"apache-747.3"); self.assertEqual(tags["apache_mod_bonjour"],"apache_mod_bonjour-12"); self.assertEqual(tags["apache_mod_perl"],"apache_mod_perl-104"); self.assertEqual(tags["apache_mod_php"],"apache_mod_php-53.4")
 def test_leopard_to_snow_removes_legacy_members(self):
  l=json.loads((ROOT/"source-releases/10.5.8.json").read_text()); s=json.loads((ROOT/"source-releases/10.6.json").read_text())
  lp={p["project"] for p in l["projects"]}; sp={p["project"] for p in s["projects"]}
  for n in ("apache1","apache_mod_perl1","apache_mod_php4","apache_mod_ssl"): self.assertIn(n,lp); self.assertNotIn(n,sp)
 def test_dav_and_ssl_integrated(self):
  self.assertTrue((ROOT/"src/powerpc/apache-747.3/httpd/modules/dav/main/mod_dav.c").is_file()); self.assertTrue((ROOT/"src/powerpc/apache-747.3/httpd/modules/ssl/mod_ssl.c").is_file())
 def test_current_module_generations(self):
  b=(ROOT/"src/powerpc/apache_mod_bonjour-12/mod_bonjour2.c").read_text(encoding="latin-1")
  for d in ("RegisterDefaultSite","RegisterUserSite","RegisterResource"): self.assertIn(d,b)
  self.assertTrue((ROOT/"src/powerpc/apache_mod_perl-104/mod_perl-2.0.4.tar.gz").is_file()); self.assertTrue((ROOT/"src/powerpc/apache_mod_php-53.4/php-5.3.4.tar.bz2").is_file())
 def test_no_old_generation_promoted(self):
  m=json.loads(MANIFEST.read_text())
  for x in m["mappings"].values(): self.assertFalse((ROOT/"src/powerpc"/x["old_tag"]).exists())
if __name__=="__main__": unittest.main()
