"""Static source audit for Apple's unchanged tcp_wrappers-19 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "src/powerpc/tcp_wrappers-19"
RR = ROOT / "src/releases/10.6.8/tcp_wrappers-19"
TREE = "ce2d7331b85f3eea00b6876b282efc14a4c18498"
MANIFEST = ROOT / "patches/tcp_wrappers-19-ppc-source-audit.json"

LEOPARD = [f"10.5.{n}" for n in range(1, 9)]
SNOW = ["10.6"] + [f"10.6.{n}" for n in range(1, 9)]

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "tcp_wrappers"]
    if len(matches) != 1:
        raise AssertionError("expected one tcp_wrappers entry in " + version)
    return matches[0]["tag"]

class TcpWrappers19PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/tcp_wrappers-19"), TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/tcp_wrappers-19"), TREE)
        self.assertEqual(
            g("diff", "--name-only", "HEAD:src/releases/10.6.8/tcp_wrappers-19",
              "HEAD:src/powerpc/tcp_wrappers-19"),
            "",
        )

    def test_release_lineage(self):
        for version in LEOPARD:
            self.assertEqual(release_tag(version), "tcp_wrappers-18", version)
        for version in SNOW:
            self.assertEqual(release_tag(version), "tcp_wrappers-19", version)

    def test_xbs_architecture_flags_reach_selected_macos_build(self):
        top = (AR / "Makefile").read_text(encoding="latin-1")
        src = (AR / "tcp_wrappers/Makefile").read_text(encoding="latin-1")
        common = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        implicit = (ROOT / "src/powerpc/CoreOSMakefiles-63/Standard/Implicit.make").read_text(encoding="latin-1")
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/Common.make", top)
        self.assertIn("$(MAKE) -C $(BuildDirectory)/$(Project) $(Environment) macos", top)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)", common)
        self.assertIn('Environment += CFLAGS="$(CFLAGS)"', common)
        self.assertIn('Environment += LDFLAGS="$(LDFLAGS)"', common)
        self.assertIn("CC_Flags  = $(CC_Archs)", implicit)
        self.assertIn("LD_Flags  = $(CC_Archs)", implicit)
        self.assertIn("CFLAGS   = $(CC_Flags)", implicit)
        self.assertIn("LDFLAGS  = $(LD_Flags)", implicit)
        self.assertIn("macos:", src)
        self.assertIn("TLI= EXTRA_CFLAGS=-DSYS_ERRLIST_DEFINED VSYSLOG= all", src)
        self.assertIn(".c.o:;\t$(CC) $(CFLAGS) $(CPPFLAGS) -c $*.c", src)
        self.assertIn("$(CC) $(RC_CFLAGS) -dynamiclib", src)
        self.assertNotIn("-arch i386", top + src)
        self.assertNotIn("-arch x86_64", top + src)

    def test_source_has_no_cpu_or_endian_selector(self):
        forbidden = (
            "__i386__", "__x86_64__", "__ppc__", "__ppc64__",
            "__LITTLE_ENDIAN__", "__BIG_ENDIAN__", "__BYTE_ORDER__",
            "__DARWIN_BYTE_ORDER",
        )
        for path in AR.rglob("*"):
            if not path.is_file() or path.suffix not in (".c", ".h"):
                continue
            text = path.read_text(encoding="latin-1")
            for token in forbidden:
                self.assertNotIn(token, text, str(path.relative_to(ROOT)))

    def test_built_ipv4_mask_path_uses_one_network_representation(self):
        misc = (AR / "tcp_wrappers/misc.c").read_text(encoding="latin-1")
        access = (AR / "tcp_wrappers/hosts_access.c").read_text(encoding="latin-1")
        src = (AR / "tcp_wrappers/Makefile").read_text(encoding="latin-1")
        self.assertIn("return (runs == 4 ? inet_addr(str) : INADDR_NONE);", misc)
        self.assertIn("addr = dot_quad_addr(string)", access)
        self.assertIn("net = dot_quad_addr(net_tok)", access)
        self.assertIn("mask = dot_quad_addr(mask_tok)", access)
        self.assertIn("return ((addr & mask) == net);", access)
        self.assertNotIn("address_range.o", src)

    def test_manifest_records_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertEqual(m["release_tree_sha"], TREE)
        self.assertTrue(m["architecture_review"]["xbs_rc_archs_reach_cflags_and_ldflags"])
        self.assertFalse(m["architecture_review"]["manual_address_range_helper_built"])

if __name__ == "__main__":
    unittest.main()
