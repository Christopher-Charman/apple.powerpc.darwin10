"""Static source audit for Apple's unchanged uucp-11 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/uucp-11"
RR = "src/releases/10.6.8/uucp-11"
TREE = "d73ef028df268cd81c5cac8e43a283763d140189"
MANIFEST = ROOT / "patches/uucp-11-ppc-source-audit.json"
PATCHES = (
    "patches/PR-3996371-conf.diff",
    "patches/PR-4383204.patch",
    "patches/PR-4883535.patch",
    "patches/PR-4905054.manpages.patch",
)

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "uucp"]
    if len(matches) != 1:
        raise AssertionError("expected one uucp entry in " + version)
    return matches[0]["tag"]

class Uucp11PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), "")
        self.assertEqual(len(g("ls-tree", "-r", "-t", "HEAD:" + AR).splitlines()), 365)
        self.assertEqual(len(g("ls-tree", "-r", "HEAD:" + AR).splitlines()), 356)

    def test_xbs_architecture_flags_reach_gnu_build(self):
        wrapper = (ROOT / AR / "Makefile").read_text(encoding="latin-1")
        common = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        gnu = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/GNUSource.make").read_text(encoding="latin-1")
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/GNUSource.make", wrapper)
        self.assertNotIn("RC_ARCHS =", wrapper)
        self.assertNotIn("ARCHS =", wrapper)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)", common)
        self.assertIn('Environment += CFLAGS="$(CFLAGS)"', common)
        self.assertIn('Environment += LDFLAGS="$(LDFLAGS)"', common)
        self.assertIn("$(Environment) $(Extra_Configure_Environment)", gnu)
        self.assertIn("Extra_Make_Flags ?= $(Environment)", gnu)

    def test_i386_optimization_has_generic_powerpc_fallback(self):
        proty = (ROOT / AR / "uucp/proty.c").read_text(encoding="latin-1")
        self.assertIn("#ifdef __GNUC__", proty)
        self.assertIn("#ifdef __i386__", proty)
        self.assertIn("#define I386_ASM", proty)
        self.assertIn('#define ROTATE(i) \\\n\tasm ("rolw $1,%0"', proty)
        self.assertIn("#else\n#define ROTATE(i) i += i + ((i & 0x8000) >> 15)", proty)
        self.assertIn("#define\tFROMLITTLE(p)  (((p)[0] & 0xff) + (((p)[1] & 0xff) << 8))", proty)
        self.assertIn("#define\tTOLITTLE(p, i) ((p)[0] = (i) & 0xff, (p)[1] = ((i) >> 8) & 0xff)", proty)

    def test_apple_patches_do_not_override_architecture(self):
        forbidden = ("powerpc", "__ppc__", "__ppc64__", "i386", "x86_64", "-arch ", "words_bigendian")
        for rel in PATCHES:
            body = (ROOT / AR / rel).read_text(encoding="latin-1").lower()
            for token in forbidden:
                self.assertNotIn(token, body, rel)

    def test_release_lineage(self):
        for version in ("10.5.1","10.5.2","10.5.3","10.5.4","10.5.5","10.5.6","10.5.7","10.5.8"):
            self.assertEqual(release_tag(version), "uucp-10", version)
        for version in ("10.6","10.6.1","10.6.2","10.6.3","10.6.4","10.6.5","10.6.6","10.6.7","10.6.8"):
            self.assertEqual(release_tag(version), "uucp-11", version)

    def test_manifest_records_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertTrue(m["architecture_review"]["generic_checksum_fallback_for_powerpc"])
        self.assertTrue(m["architecture_review"]["wire_endian_encoding_byte_explicit"])

if __name__ == "__main__":
    unittest.main()
