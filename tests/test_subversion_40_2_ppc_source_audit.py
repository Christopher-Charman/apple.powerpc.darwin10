"""Static source audit for Apple's unchanged subversion-40.2 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/subversion-40.2"
RR = "src/releases/10.6.8/subversion-40.2"
TREE = "52301a403c7642652d97d0cae03a377b979763fe"
MANIFEST = ROOT / "patches/subversion-40.2-ppc-source-audit.json"

SNOW_TAGS = {
    "10.6": "subversion-33",
    "10.6.1": "subversion-33",
    "10.6.2": "subversion-35",
    "10.6.3": "subversion-35",
    "10.6.4": "subversion-35",
    "10.6.5": "subversion-35",
    "10.6.6": "subversion-35",
    "10.6.7": "subversion-40.1",
    "10.6.8": "subversion-40.2",
}

PATCHES = (
    "files/build_get-py-info.py.diff",
    "files/configure.diff",
    "files/Makefile.in.diff",
    "files/spawn.diff",
    "files/xcode.diff",
    "files/fix-build-outputs.mk.ed",
)

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    entries = [p for p in data["projects"] if p["project"] == "subversion"]
    if len(entries) != 1:
        raise AssertionError("expected one subversion entry in " + version)
    return entries[0]["tag"]

class Subversion402PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE)
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), "")

    def test_final_snow_lineage(self):
        for version, expected in SNOW_TAGS.items():
            self.assertEqual(tag(version), expected, version)

    def test_gnu_xbs_architecture_path(self):
        top = (ROOT / AR / "Makefile").read_text(encoding="latin-1")
        common = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        implicit = (ROOT / "src/powerpc/CoreOSMakefiles-63/Standard/Implicit.make").read_text(encoding="latin-1")
        self.assertIn("CoreOS/ReleaseControl/GNUSource.make", top)
        self.assertNotIn("VALID_ARCHS", top)
        self.assertNotIn("ARCHS =", top)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)", common)
        self.assertIn("CC_Flags  = $(CC_Archs)", implicit)
        self.assertIn("CFLAGS   = $(CC_Flags)", implicit)
        self.assertIn('ARCHFLAGS="$(RC_CFLAGS)"', top)
        self.assertIn("--without-berkeley-db", top)

    def test_apple_patches_preserve_architecture_flags(self):
        configure = (ROOT / AR / "files/configure.diff").read_text(encoding="latin-1")
        mk = (ROOT / AR / "files/Makefile.in.diff").read_text(encoding="latin-1")
        self.assertIn(r"\\$CC \\$RC_CFLAGS -dynamiclib", configure)
        self.assertIn(r"\\$CC \\$RC_CFLAGS \\$allow_undefined_flag -o \\$lib -bundle", configure)
        self.assertIn("$(CPPFLAGS) $(CFLAGS) $(SWIG_PY_INCLUDES)", mk)
        self.assertIn("$(CPPFLAGS) $(CFLAGS) $(SWIG_RB_INCLUDES)", mk)
        for rel in PATCHES:
            text = (ROOT / AR / rel).read_text(encoding="latin-1")
            self.assertNotIn("VALID_ARCHS", text, rel)
            self.assertNotIn("x86_64", text, rel)
            self.assertNotIn("i386", text, rel)

    def test_autoconf_recognizes_powerpc_darwin(self):
        ac = (ROOT / AR / "subversion/configure.ac").read_text(encoding="latin-1")
        guess = (ROOT / AR / "subversion/build/config.guess").read_text(encoding="latin-1")
        sub = (ROOT / AR / "subversion/build/config.sub").read_text(encoding="latin-1")
        self.assertIn("powerpc-apple-darwin*)", ac)
        self.assertIn("unknown) UNAME_PROCESSOR=powerpc ;;", guess)
        self.assertIn("echo ${UNAME_PROCESSOR}-apple-darwin${UNAME_RELEASE}", guess)
        self.assertIn("powerpc64", sub)

    def test_pinned_manifest(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertEqual(m["release_tree_sha"], TREE)
        self.assertEqual(m["upstream_version"], "1.6.16")
        self.assertEqual(m["upstream_source_sha1"], "c1a050bd8ad2444eb6729b8a7f451960711af2df")
        self.assertTrue(m["architecture_review"]["configure_recognizes_powerpc_darwin"])
        self.assertFalse(m["architecture_review"]["apple_patch_intel_only_selector"])

if __name__ == "__main__":
    unittest.main()
