"""Static source audit for Apple's unchanged syslog-100.2 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "src/powerpc/syslog-100.2"
RR = ROOT / "src/releases/10.6.8/syslog-100.2"
TREE = "8bd506ec9ed2c22f34cfbeffb656bfdbbae78091"
MANIFEST = ROOT / "patches/syslog-100.2-ppc-source-audit.json"

SNOW_TAGS = {
    "10.6": "syslog-97.1",
    "10.6.1": "syslog-97.1",
    "10.6.2": "syslog-97.1",
    "10.6.3": "syslog-100.0.1",
    "10.6.4": "syslog-100.2",
    "10.6.5": "syslog-100.2",
    "10.6.6": "syslog-100.2",
    "10.6.7": "syslog-100.2",
    "10.6.8": "syslog-100.2",
}

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "syslog"]
    if len(matches) != 1:
        raise AssertionError("expected one syslog entry in " + version)
    return matches[0]["tag"]

class Syslog1002PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/syslog-100.2"), TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/syslog-100.2"), TREE)
        self.assertEqual(
            g("diff", "--name-only", "HEAD:src/releases/10.6.8/syslog-100.2",
              "HEAD:src/powerpc/syslog-100.2"),
            "",
        )

    def test_snow_lineage(self):
        for version, expected in SNOW_TAGS.items():
            self.assertEqual(release_tag(version), expected, version)

    def test_bsdcommon_propagates_selected_architecture(self):
        bsd = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/BSDCommon.make").read_text(encoding="latin-1")
        common = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/Common.make", bsd)
        self.assertIn('make recurse TARGET=$@ RC_ARCHS="$(RC_ARCHS)"', bsd)
        self.assertIn("$(CC) $($(STYLE)_CFLAGS) -c", bsd)
        self.assertIn("$(CC) $(RELEASE_LDFLAGS) -o", bsd)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)", common)

        makefiles = [
            AR / "Makefile",
            AR / "aslcommon/Makefile",
            AR / "aslmanager.tproj/Makefile",
            AR / "syslogd.tproj/Makefile",
            AR / "util.tproj/Makefile",
        ]
        for path in makefiles:
            text = path.read_text(encoding="latin-1")
            self.assertIn("CoreOS/ReleaseControl/BSDCommon.make", text)
            self.assertNotIn("VALID_ARCHS", text)
            self.assertNotIn("ARCHS =", text)

    def test_mig_uses_selected_single_architecture(self):
        text = (AR / "aslcommon/Makefile").read_text(encoding="latin-1")
        self.assertIn("Extra_MIG_Flags = -arch $(firstword $(RC_ARCHS))", text)

    def test_component_has_no_cpu_or_endian_selector(self):
        forbidden = (
            "__i386__", "__x86_64__", "__ppc__", "__ppc64__",
            "WORDS_BIGENDIAN", "__BYTE_ORDER", "__DARWIN_BYTE_ORDER",
        )
        for path in AR.rglob("*"):
            if not path.is_file() or path.suffix not in (".c", ".h", ".defs"):
                continue
            text = path.read_text(encoding="latin-1")
            for token in forbidden:
                self.assertNotIn(token, text, str(path.relative_to(ROOT)))

    def test_asl_store_conversion_handles_big_endian(self):
        action = (AR / "syslogd.tproj/asl_action.c").read_text(encoding="latin-1")
        core = (ROOT / "src/powerpc/Libc-594.9.5/gen/asl_core.c").read_text(encoding="latin-1")
        self.assertIn("asl_core_htonq(xid)", action)
        self.assertIn("asl_core_ntohq(xid)", action)
        hton = core[core.index("asl_core_htonq"):core.index("asl_core_ntohq")]
        self.assertIn("#ifdef __BIG_ENDIAN__", hton)
        self.assertIn("return n;", hton)
        ntoh = core[core.index("asl_core_ntohq"):core.index("asl_core_new_msg_id")]
        self.assertIn("#ifdef __BIG_ENDIAN__", ntoh)
        self.assertIn("return n;", ntoh)

    def test_leopard_manifest_provides_ppc32_precedent(self):
        plist = (ROOT / "tooling/darwinbuild/plists/9A581.plist").read_text(encoding="latin-1")
        self.assertIn('RC_ARCHS = "ppc i386";', "\n".join(plist.splitlines()[:25]))
        start = plist.index("\t\tsyslog = {")
        end = plist.index("\n\t\t};", start)
        block = plist[start:end]
        self.assertIn("version = 64;", block)
        self.assertNotIn("RC_ARCHS", block)

    def test_manifest_records_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertEqual(m["release_tree_sha"], TREE)
        self.assertTrue(m["architecture_review"]["asl_store_conversion_handles_big_endian"])
        self.assertTrue(m["architecture_review"]["historical_leopard_ppc32_scope"])

if __name__ == "__main__":
    unittest.main()
