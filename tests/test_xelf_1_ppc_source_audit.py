"""Static source audit for Apple's unchanged xelf-1 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/xelf-1"
RR = "src/releases/10.6.8/xelf-1"
TREE = "5f8d9e9fa8a6b330d925f675a502936d603a57f4"
MANIFEST = ROOT / "patches/xelf-1-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "xelf"]
    if len(matches) != 1:
        raise AssertionError("expected one xelf entry in " + version)
    return matches[0]["tag"]

class Xelf1PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), "")
        self.assertEqual(len(g("ls-tree", "-r", "HEAD:" + AR).splitlines()), 97)

    def test_pinned_build_policy_blobs(self):
        expected = {
            "Makefile": "a058dc86e57686a4a3809cfb5fa3c51b37409c16",
            "flex/Makefile.in": "78a73154d8db07bc3a2367e05cba99ab3e6515af",
            "flex/conf.in": "21f1ad439d052f5c94eedb347696e920ccdb04f3",
            "lex.sh": "13aec6c1f9bf0ff0c985dcc8b48dd4882e141eca",
        }
        for path, sha in expected.items():
            self.assertEqual(g("rev-parse", "HEAD:" + AR + "/" + path), sha, path)

    def test_exact_release_spans_leopard_and_snow(self):
        for n in range(1, 9):
            self.assertEqual(release_tag(f"10.5.{n}"), "xelf-1")
        self.assertEqual(release_tag("10.6"), "xelf-1")
        for n in range(1, 9):
            self.assertEqual(release_tag(f"10.6.{n}"), "xelf-1")

    def test_wrapper_inherits_xbs_and_publishes_symmetric_32_bit_tool(self):
        make = (ROOT / AR / "Makefile").read_text()
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/GNUSource.make", make)
        self.assertIn("@for arch in $(RC_ARCHS); do", make)
        self.assertIn("ppc64|x86_64)", make)
        self.assertIn("lipo -remove $$arch", make)
        self.assertNotIn("ppc|ppc64)", make)

    def test_flex_build_uses_configured_flags_without_cpu_selector(self):
        make = (ROOT / AR / "flex/Makefile.in").read_text()
        self.assertIn("CFLAGS = @CFLAGS@", make)
        self.assertIn("CC = @CC@", make)
        self.assertIn("$(CC) $(CFLAGS) -o $(FLEX) $(LDFLAGS)", make)
        self.assertIn("$(AR) cru $(FLEXLIB) $(LIBOBJS)", make)

        conf = (ROOT / AR / "flex/conf.in").read_text()
        for token in ("__ppc__", "__ppc64__", "__i386__", "__x86_64__", "WORDS_BIGENDIAN"):
            self.assertNotIn(token, conf)

        lex = (ROOT / AR / "lex.sh").read_text()
        self.assertIn("exec /usr/local/bin/flex-2.5.4", lex)
        self.assertNotIn("uname", lex)
        self.assertNotIn("arch", lex.lower())

    def test_manifest_records_unchanged_32_bit_acceptance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["apple_tag"]["tree_sha"], TREE)
        self.assertTrue(m["architecture_review"]["ppc32_shipped_continuity"])
        self.assertTrue(m["architecture_review"]["removes_ppc64_and_x86_64_symmetrically"])
        self.assertFalse(m["architecture_review"]["intel_only_selector"])

if __name__ == "__main__":
    unittest.main()
