"""Static source audit for Apple's unchanged tidy-15.3.6 PowerPC tree."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "src/powerpc/tidy-15.3.6"
RR = ROOT / "src/releases/10.6.8/tidy-15.3.6"
TREE = "2b5b06e8daf3b227e7a65915a4ef08c0154c3102"
MANIFEST = ROOT / "patches/tidy-15.3.6-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "tidy"]
    if len(matches) != 1:
        raise AssertionError("expected one tidy entry in " + version)
    return matches[0]["tag"]

class Tidy1536PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/tidy-15.3.6"), TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/tidy-15.3.6"), TREE)
        self.assertEqual(
            g("diff", "--name-only", "HEAD:src/releases/10.6.8/tidy-15.3.6",
              "HEAD:src/powerpc/tidy-15.3.6"),
            "",
        )

    def test_release_lineage(self):
        expected = {}
        for v in ("10.5.1","10.5.2"):
            expected[v] = "tidy-13"
        for v in ("10.5.3","10.5.4","10.5.5","10.5.6"):
            expected[v] = "tidy-14"
        for v in ("10.5.7","10.5.8"):
            expected[v] = "tidy-15.2"
        for v in ("10.6","10.6.1","10.6.2","10.6.3","10.6.4"):
            expected[v] = "tidy-15.3"
        for v in ("10.6.5","10.6.6","10.6.7","10.6.8"):
            expected[v] = "tidy-15.3.6"
        for version, tag in expected.items():
            self.assertEqual(release_tag(version), tag, version)

    def test_library_and_executable_architecture_scopes_are_deliberate(self):
        top = (AR / "Makefile").read_text(encoding="latin-1")
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/Common.make", top)
        self.assertIn(
            """EXECFLAGS = $(shell echo "$(CFLAGS)" | sed 's/-arch ppc64//g;s/-arch x86_64//g')""",
            top,
        )
        self.assertIn('CFLAGS="$(CFLAGS) -fno-common"', top)
        self.assertIn('CFLAGS="$(EXECFLAGS) -fno-common"', top)
        self.assertIn("$(CC) $(CFLAGS) -dynamiclib", top)

    def test_gmake_preserves_inherited_architecture_flags(self):
        make = (AR / "tidy/build/gmake/Makefile").read_text(encoding="latin-1")
        common = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)", common)
        self.assertIn("CFLAGS+= -DTIDY_APPLE_CHANGES=1", (AR / "Makefile").read_text(encoding="latin-1"))
        self.assertIn("CFLAGS+= -isysroot $(SDKROOT)", make)
        self.assertIn("$(CC) $(CFLAGS) $(OTHERCFLAGS) -o $@ -c $<", make)
        self.assertIn("$(CC) $(CFLAGS) $(OTHERCFLAGS) -mdynamic-no-pic -o $@", make)

    def test_macos_source_path_is_cpu_neutral(self):
        platform = (AR / "tidy/include/platform.h").read_text(encoding="latin-1")
        self.assertIn("#elif defined(__APPLE__) && defined(__MACH__)", platform)
        self.assertIn("#define MAC_OS_X", platform)
        mac = platform[platform.index("#elif defined(__APPLE__) && defined(__MACH__)"):]
        mac = mac[:mac.index("/* Apple Inc. Changes:")]
        for token in ("__ppc__", "__ppc64__", "__i386__", "__x86_64__"):
            self.assertNotIn(token, mac)

    def test_unicode_endian_handling_is_explicit_encoding_logic(self):
        utf = (AR / "tidy/src/utf8.h").read_text(encoding="latin-1")
        stream = (AR / "tidy/src/streamio.c").read_text(encoding="latin-1")
        self.assertIn("#define UNICODE_BOM_BE   0xFEFF", utf)
        self.assertIn("#define UNICODE_BOM_LE   0xFFFE", utf)
        self.assertIn("in->encoding != UTF16 && in->encoding != UTF16BE", stream)

    def test_manifest_records_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertEqual(m["release_tree_sha"], TREE)
        self.assertEqual(m["architecture_review"]["executable_policy_removes"], ["ppc64","x86_64"])
        self.assertTrue(m["architecture_review"]["executable_policy_is_symmetric_32_bit"])

if __name__ == "__main__":
    unittest.main()
