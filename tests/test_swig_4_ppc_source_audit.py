"""Static source audit for Apple's unchanged swig-4 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "src/powerpc/swig-4"
RR = ROOT / "src/releases/10.6.8/swig-4"
TREE = "76440222b91c951be73eaf54d6bee52ee1bd7972"
MANIFEST = ROOT / "patches/swig-4-ppc-source-audit.json"

VERSIONS = [f"10.5.{n}" for n in range(1, 9)] + ["10.6"] + [
    f"10.6.{n}" for n in range(1, 9)
]

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "swig"]
    if len(matches) != 1:
        raise AssertionError("expected one swig entry in " + version)
    return matches[0]["tag"]

class Swig4PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/swig-4"), TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/swig-4"), TREE)
        self.assertEqual(
            g("diff", "--name-only", "HEAD:src/releases/10.6.8/swig-4",
              "HEAD:src/powerpc/swig-4"),
            "",
        )

    def test_same_release_spans_leopard_and_snow(self):
        for version in VERSIONS:
            self.assertEqual(release_tag(version), "swig-4", version)
        plist = (ROOT / "tooling/darwinbuild/plists/9A581.plist").read_text(encoding="latin-1")
        self.assertIn('RC_ARCHS = "ppc i386";', "\n".join(plist.splitlines()[:25]))
        start = plist.index("\t\tswig = {")
        end = plist.index("\n\t\t};", start)
        block = plist[start:end]
        self.assertIn("version = 4;", block)
        self.assertNotIn("RC_ARCHS", block)

    def test_xbs_architecture_flags_reach_configure(self):
        top = (AR / "Makefile").read_text(encoding="latin-1")
        common = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        implicit = (ROOT / "src/powerpc/CoreOSMakefiles-63/Standard/Implicit.make").read_text(encoding="latin-1")
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/Common.make", top)
        self.assertIn("$(Environment) $(SRCROOT)/$(Project)/configure", top)
        self.assertNotIn("VALID_ARCHS", top)
        self.assertNotIn("ARCHS =", top)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)", common)
        self.assertIn('Environment += CFLAGS="$(CFLAGS)"', common)
        self.assertIn('Environment += LDFLAGS="$(LDFLAGS)"', common)
        self.assertIn("CC_Flags  = $(CC_Archs)", implicit)
        self.assertIn("LD_Flags  = $(CC_Archs)", implicit)
        self.assertIn("CFLAGS   = $(CC_Flags)", implicit)
        self.assertIn("LDFLAGS  = $(LD_Flags)", implicit)

    def test_bundled_config_recognizes_darwin_powerpc(self):
        guess = (AR / "swig/Tools/config/config.guess").read_text(encoding="latin-1")
        sub = (AR / "swig/Tools/config/config.sub").read_text(encoding="latin-1")
        configure = (AR / "swig/configure.in").read_text(encoding="latin-1")
        self.assertIn("powerpc) UNAME_PROCESSOR=powerpc ;;", guess)
        self.assertIn("echo ${UNAME_PROCESSOR}-apple-darwin${UNAME_RELEASE}", guess)
        self.assertIn("powerpc64", sub)
        self.assertIn("*-*-darwin*)", configure)

    def test_compiler_source_has_no_cpu_or_endian_selector(self):
        forbidden = (
            "__i386__", "__x86_64__", "__ppc__", "__ppc64__",
            "WORDS_BIGENDIAN", "__BYTE_ORDER", "__DARWIN_BYTE_ORDER",
        )
        for path in (AR / "swig/Source").rglob("*"):
            if not path.is_file() or path.suffix not in (".c", ".cxx", ".h", ".i"):
                continue
            text = path.read_text(encoding="latin-1")
            for token in forbidden:
                self.assertNotIn(token, text, str(path.relative_to(ROOT)))

    def test_apple_patches_are_architecture_neutral(self):
        for rel in ("files/Makefile.in.diff", "files/Source__Makefile.in.diff"):
            text = (AR / rel).read_text(encoding="latin-1")
            for token in ("VALID_ARCHS", "ARCHS =", "i386", "x86_64", "__ppc__"):
                self.assertNotIn(token, text, rel)

    def test_manifest_records_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertEqual(m["release_tree_sha"], TREE)
        self.assertEqual(m["apple_commit"], "836b57789cfccd03662b04e476b4c1101f3fe536")
        self.assertTrue(m["architecture_review"]["historical_same_source_ppc32"])

if __name__ == "__main__":
    unittest.main()
