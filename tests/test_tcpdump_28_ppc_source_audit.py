"""Cumulative source audit for tcpdump-28 PowerPC packet alignment."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/tcpdump-28"
RR = "src/releases/10.6.8/tcpdump-28"
TREE_ACTIVE = "8a75470a8cd892ffd4397e6cdd39c9490b07b7fe"
TREE_RELEASE = "45314e6bfba73aa82752e8c12d9cb2fe9292cf91"
CONFIG_ACTIVE = "af82edd7c1235db46db8083f2768672ede81494d"
CONFIG_RELEASE = "e8e9bd818569b5f8282402714f6600b024da1173"
LEAF = "tcpdump/config.h"
MANIFEST = ROOT / "patches/tcpdump-28-ppc-source-audit.json"
INSERTION = (
    "/* PowerPC packet fields can be unaligned; use the safe extractors. */\n"
    "#if defined(__ppc__) || defined(__ppc64__) || defined(__POWERPC__)\n"
    "#define LBL_ALIGN 1\n"
    "#endif\n"
)
ANCHOR = "/* define if unaligned memory accesses fail */\n/* #undef LBL_ALIGN */\n"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "tcpdump"]
    if len(matches) != 1:
        raise AssertionError("expected one tcpdump entry in " + version)
    return matches[0]["tag"]

class Tcpdump28PPCSourceAudit(unittest.TestCase):
    def test_exact_cumulative_tree_delta(self):
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE_ACTIVE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE_RELEASE)
        self.assertEqual(g("rev-parse", "HEAD:" + AR + "/" + LEAF), CONFIG_ACTIVE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR + "/" + LEAF), CONFIG_RELEASE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), LEAF)

    def test_active_config_is_exact_pr260_correction(self):
        pristine = (ROOT / RR / LEAF).read_text()
        active = (ROOT / AR / LEAF).read_text()
        self.assertEqual(pristine.count(ANCHOR), 1)
        self.assertEqual(active, pristine.replace(ANCHOR, ANCHOR + INSERTION))
        self.assertEqual(active.count("#define LBL_ALIGN 1"), 1)

    def test_guard_reaches_safe_real_packet_reader(self):
        active = ROOT / AR
        config = (active / LEAF).read_text()
        extract = (active / "tcpdump/extract.h").read_text()
        reader = (active / "tcpdump/print-ip.c").read_text()
        project = (active / "tcpdump.xcodeproj/project.pbxproj").read_text()
        self.assertIn("#if defined(__ppc__) || defined(__ppc64__) || defined(__POWERPC__)", config)
        self.assertIn("#ifdef LBL_ALIGN", extract)
        self.assertIn("__attribute__((packed)) unaligned_u_int16_t", extract)
        self.assertIn("__attribute__((packed)) unaligned_u_int32_t", extract)
        self.assertIn("HAVE_CONFIG_H,", project)
        self.assertIn("print-ip.c in Sources", project)
        self.assertLess(reader.index('#include "config.h"'), reader.index('#include "extract.h"'))
        self.assertIn("EXTRACT_16BITS(&cp[2])", reader)

    def test_release_lineage(self):
        self.assertEqual(release_tag("10.5.8"), "tcpdump-23")
        for version in ("10.6", "10.6.1", "10.6.2"):
            self.assertEqual(release_tag(version), "tcpdump-27", version)
        for version in ("10.6.3", "10.6.4", "10.6.5", "10.6.6", "10.6.7", "10.6.8"):
            self.assertEqual(release_tag(version), "tcpdump-28", version)

    def test_manifest_records_existing_correction_only(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none in this acceptance; validates the existing PR #260 PowerPC LBL_ALIGN correction")
        self.assertEqual(m["changed_leaf_paths"], [LEAF])
        self.assertEqual(m["prior_source_pr"], 260)
        self.assertEqual(m["architecture_review"]["exact_ppc_guard"],
                         ["__ppc__", "__ppc64__", "__POWERPC__"])

if __name__ == "__main__":
    unittest.main()
