"""Cumulative source audit for webdavfs-293.2 NetFS PPC64 restoration."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/webdavfs-293.2"
RR = "src/releases/10.6.8/webdavfs-293.2"
TREE_ACTIVE = "9ca0e39bc4f8af84b6aecc14ff16e9e9dab0ca80"
TREE_RELEASE = "08f072506c887565f1124dab9854c5a786ee74b6"
LEAF = "webdavfs.xcodeproj/project.pbxproj"
PROJECT_ACTIVE = "4a0fcb3ef4bb16bc365aa6f8da7dc45a74de0aa8"
PROJECT_RELEASE = "9dfa991f5fb8542f571dd458e73aef939ed28d4a"
OLD = 'ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc";'
NEW = 'ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc ppc64";'
MANIFEST = ROOT / "patches/webdavfs-293.2-ppc-source-audit.json"
LEGACY = ROOT / "patches/webdavfs-293.2-netfs-ppc64.json"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "webdavfs"]
    if len(matches) != 1:
        raise AssertionError("expected one webdavfs entry in " + version)
    return matches[0]["tag"]

class Webdavfs2932PPCSourceAudit(unittest.TestCase):
    def test_exact_cumulative_tree_delta(self):
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE_ACTIVE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE_RELEASE)
        self.assertEqual(g("rev-parse", "HEAD:" + AR + "/" + LEAF), PROJECT_ACTIVE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR + "/" + LEAF), PROJECT_RELEASE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), LEAF)
        self.assertEqual(len(g("ls-tree", "-r", "-t", "HEAD:" + AR).splitlines()), 68)
        self.assertEqual(len(g("ls-tree", "-r", "-t", "HEAD:" + RR).splitlines()), 68)

    def test_delta_remains_exact_four_config_restoration(self):
        pristine = (ROOT / RR / LEAF).read_text()
        active = (ROOT / AR / LEAF).read_text()
        self.assertEqual(pristine.count(OLD), 4)
        self.assertEqual(active, pristine.replace(OLD, NEW))
        self.assertEqual(active.count(NEW), 4)
        self.assertIn('VALID_ARCHS = "ppc64 i386 ppc x86_64";', active)
        self.assertIn('target = 8FBFB53B0F868C36000B3B9B /* webdavlib */;', active)

    def test_scope_does_not_widen_legacy_targets(self):
        active = (ROOT / AR / LEAF).read_text()
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["architecture_review"]["webdavplugin_ppc64_configurations"], 2)
        self.assertEqual(m["architecture_review"]["webdavlib_ppc64_configurations"], 2)
        self.assertFalse(m["architecture_review"]["legacy_webdav_targets_widened"])
        self.assertEqual(active.count(NEW), 4)

    def test_release_lineage(self):
        expected = {
            "10.5.8":"webdavfs-252.8",
            "10.6":"webdavfs-291",
            "10.6.1":"webdavfs-291",
            "10.6.2":"webdavfs-293",
            "10.6.3":"webdavfs-293",
            "10.6.4":"webdavfs-293",
            "10.6.5":"webdavfs-293.1",
            "10.6.6":"webdavfs-293.1",
            "10.6.7":"webdavfs-293.2",
            "10.6.8":"webdavfs-293.2",
        }
        for version, tag in expected.items():
            self.assertEqual(release_tag(version), tag, version)

    def test_acceptance_and_legacy_provenance_are_bound(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["prior_source_pr"], 146)
        self.assertEqual(m["changed_leaf_paths"], [LEAF])
        legacy = json.loads(LEGACY.read_text())
        self.assertEqual(legacy["reviewer"], "independently accepted by webdavfs-293.2 cumulative PowerPC source audit")
        self.assertEqual(legacy["independent_acceptance"], "docs/provenance/webdavfs-293.2-ppc-source-audit.md")

if __name__ == "__main__":
    unittest.main()
