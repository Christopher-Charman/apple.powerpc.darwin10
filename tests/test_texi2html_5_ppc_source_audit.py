"""Static source audit for Apple's unchanged texi2html-5 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "src/powerpc/texi2html-5"
RR = ROOT / "src/releases/10.6.8/texi2html-5"
TREE = "8039a64dd9756558a7550023da15ae2c6449bc19"
SOURCE_TREE = "5130685d2253894b2f6eafdcb120b419542aa6ed"
MANIFEST = ROOT / "patches/texi2html-5-ppc-source-audit.json"

VERSIONS = [f"10.5.{n}" for n in range(1, 9)] + ["10.6"] + [
    f"10.6.{n}" for n in range(1, 9)
]
NATIVE_SUFFIXES = {".c", ".cc", ".cpp", ".cxx", ".m", ".mm", ".s", ".S", ".asm"}

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "texi2html"]
    if len(matches) != 1:
        raise AssertionError("expected one texi2html entry in " + version)
    return matches[0]["tag"]

class Texi2Html5PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/texi2html-5"), TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/texi2html-5"), TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/texi2html-5/texi2html"), SOURCE_TREE)
        self.assertEqual(
            g("diff", "--name-only", "HEAD:src/releases/10.6.8/texi2html-5",
              "HEAD:src/powerpc/texi2html-5"),
            "",
        )

    def test_same_release_spans_leopard_and_snow(self):
        for version in VERSIONS:
            self.assertEqual(release_tag(version), "texi2html-5", version)

    def test_installed_payload_is_script_only(self):
        source = AR / "texi2html"
        native = [
            str(path.relative_to(ROOT))
            for path in source.rglob("*")
            if path.is_file() and path.suffix in NATIVE_SUFFIXES
        ]
        self.assertEqual(native, [])
        script = (source / "texi2html.pl").read_text(encoding="latin-1")
        makein = (source / "Makefile.in").read_text(encoding="latin-1")
        configure = (source / "configure").read_text(encoding="latin-1")
        self.assertTrue(script.startswith("#! @PERL@"))
        self.assertIn("PERL = @PERL@", makein)
        self.assertIn("bin_SCRIPTS = texi2html", makein)
        self.assertIn("set dummy perl; ac_word=$2", configure)
        self.assertIn("s,@PERL@,$PERL,;t t", configure)

    def test_apple_wrapper_applies_no_local_patch(self):
        top = (AR / "Makefile").read_text(encoding="latin-1")
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/GNUSource.make", top)
        self.assertIn("AEP_Patches    =", top)
        self.assertNotIn("AEP_Patches    = \\", top)

    def test_manifest_records_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertEqual(m["release_tree_sha"], TREE)
        self.assertEqual(m["architecture_review"]["native_source_files"], 0)
        self.assertTrue(m["architecture_review"]["historical_same_source_ppc32"])

if __name__ == "__main__":
    unittest.main()
