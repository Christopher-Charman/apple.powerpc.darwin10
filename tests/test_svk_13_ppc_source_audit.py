"""Static source audit for Apple's unchanged svk-13 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "src/powerpc/svk-13"
RR = ROOT / "src/releases/10.6.8/svk-13"
TREE = "a2e7021946d027d98d18f8c3ccb58977334a7c61"
MANIFEST = ROOT / "patches/svk-13-ppc-source-audit.json"

LEOPARD = [f"10.5.{n}" for n in range(1, 9)]
SNOW = ["10.6"] + [f"10.6.{n}" for n in range(1, 9)]

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    entries = [p for p in data["projects"] if p["project"] == "svk"]
    if len(entries) != 1:
        raise AssertionError("expected one svk entry in " + version)
    return entries[0]["tag"]

class SVK13PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/svk-13"), TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/svk-13"), TREE)
        self.assertEqual(g("diff", "--name-only", "HEAD:src/releases/10.6.8/svk-13", "HEAD:src/powerpc/svk-13"), "")

    def test_release_lineage(self):
        for version in LEOPARD:
            self.assertEqual(release_tag(version), "svk-9", version)
        for version in SNOW:
            self.assertEqual(release_tag(version), "svk-13", version)

    def test_recursive_packages_receive_selected_archflags(self):
        top = (AR / "Makefile").read_text(encoding="latin-1")
        modules = (AR / "modules/Makefile").read_text(encoding="latin-1")
        inc = (AR / "modules/Makefile.inc").read_text(encoding="latin-1")
        self.assertIn("VERSIONER_PERL_VERSION", top)
        self.assertIn("make -C modules install", top)
        self.assertEqual(modules.count('ARCHFLAGS="$(RC_CFLAGS)"'), 4)
        for name in ("SVN-Dump", "SVN-Simple", "SVN-Mirror", "SVK"):
            self.assertIn("\t" + name, modules)
        self.assertIn("perl Makefile.PL $(PLARGS)", inc)
        self.assertIn("make $(MAKEARGS)", inc)
        self.assertNotIn("i386", modules)
        self.assertNotIn("x86_64", modules)

    def test_snow_perl_consumes_archflags_for_extensions(self):
        cfg = (ROOT / "src/powerpc/perl-63/5.10/fix/Config_heavy.pl.ex").read_text(encoding="latin-1")
        readme = (ROOT / "src/powerpc/perl-63/5.10/fix/README.macosx.ed").read_text(encoding="latin-1")
        self.assertIn("exists($ENV{ARCHFLAGS}) ? $ENV{ARCHFLAGS}", cfg)
        for key in ("ccflags => 1", "lddlflags => 1", "ldflags => 1"):
            self.assertIn(key, cfg)
        self.assertIn('$value = "$archflags $value"', cfg)
        self.assertIn("environment variable ARCHFLAGS", readme)

    def test_apple_local_patches_do_not_select_intel(self):
        patch_paths = [
            AR / "modules/SVK/disable-log4perl.diff",
            AR / "modules/SVK/munge-inc.diff",
            AR / "modules/SVK/munge-inc-Makefile.diff",
            AR / "modules/SVN-Mirror/disable-vcp.diff",
        ]
        for path in patch_paths:
            text = path.read_text(encoding="latin-1")
            for token in ("VALID_ARCHS", "x86_64", "i386"):
                self.assertNotIn(token, text, str(path.relative_to(ROOT)))

    def test_leopard_manifest_retains_ppc32_scope(self):
        plist = (ROOT / "tooling/darwinbuild/plists/9A581.plist").read_text(encoding="latin-1")
        self.assertIn('RC_ARCHS = "ppc i386";', "\n".join(plist.splitlines()[:25]))
        start = plist.index("\t\tsvk = {")
        end = plist.index("\n\t\t};", start)
        block = plist[start:end]
        self.assertIn("version = 9;", block)
        self.assertNotIn("RC_ARCHS", block)

    def test_manifest_records_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertEqual(m["release_tree_sha"], TREE)
        self.assertTrue(m["architecture_review"]["recursive_packages_receive_archflags_from_rc_cflags"])
        self.assertTrue(m["architecture_review"]["historical_leopard_ppc32_scope"])

if __name__ == "__main__":
    unittest.main()
