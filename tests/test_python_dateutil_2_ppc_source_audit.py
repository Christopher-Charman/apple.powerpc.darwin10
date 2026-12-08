"""Static source audit for Apple's unchanged python_dateutil-2 package."""
import json,tarfile,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/python_dateutil-2"
RR="src/releases/10.6.8/python_dateutil-2"
TREE="b12b228b04df8e93f9cc49b4b8207b0709552770"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class PythonDateutil2PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_package_is_pure_python(self):
        with tarfile.open(str(ROOT/AR/"python-dateutil-1.2.tar.gz"),"r:gz") as tf:
            names=tf.getnames()
            setup=next(n for n in names if n.endswith("/setup.py"))
            setup_text=tf.extractfile(setup).read().decode("latin-1")
        native=[n for n in names if n.endswith((".c",".m",".mm",".cpp",".cc",".S",".s"))]
        self.assertEqual(native,[])
        self.assertIn('packages = ["dateutil", "dateutil.zoneinfo"]',setup_text)
        self.assertNotIn("Extension(",setup_text)
        self.assertNotIn("ext_modules",setup_text)

    def test_wrapper_has_no_component_architecture_override(self):
        s=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        self.assertIn("ReleaseControl/Common.make",s)
        self.assertNotIn("ARCHS =",s)
        self.assertNotIn("VALID_ARCHS",s)

    def test_manifest(self):
        m=json.loads((ROOT/"patches/python_dateutil-2-ppc-source-audit.json").read_text())
        self.assertEqual(m["mutation"],"none")
        self.assertTrue(m["architecture_review"]["pure_python"])
        self.assertFalse(m["architecture_review"]["native_extensions"])

if __name__=="__main__":
    unittest.main()
