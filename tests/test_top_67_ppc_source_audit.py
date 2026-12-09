"""Cumulative source audit for top-67 PowerPC architecture restoration."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/top-67"
RR = "src/releases/10.6.8/top-67"
TREE_ACTIVE = "c0b1bef4912183f6734d6372ff974a9623a67189"
TREE_RELEASE = "90da75875c3f9987fdf0247a9cf583830582ef35"
PROJECT_ACTIVE = "aef4c27b9a1447057f9850e8446c34a21fd11a67"
PROJECT_RELEASE = "d9607246caf342160cc412d3b9e098d0cd4a2988"
LEAF = "top.xcodeproj/project.pbxproj"
OLD = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
NEW = "\t\t\t\tARCHS = ppc;"
NATIVE = '\t\t\t\tARCHS = "$(NATIVE_ARCH)";'
MANIFEST = ROOT / "patches/top-67-ppc-source-audit.json"
LEGACY = ROOT / "patches/top-67-ppc-target-arch.json"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "top"]
    if len(matches) != 1:
        raise AssertionError("expected one top entry in " + version)
    return matches[0]["tag"]

class Top67PPCSourceAudit(unittest.TestCase):
    def test_exact_cumulative_tree_delta(self):
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE_ACTIVE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE_RELEASE)
        self.assertEqual(g("rev-parse", "HEAD:" + AR + "/" + LEAF), PROJECT_ACTIVE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR + "/" + LEAF), PROJECT_RELEASE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), LEAF)

    def test_project_delta_is_exact_pr113_restoration(self):
        pristine = (ROOT / RR / LEAF).read_text()
        active = (ROOT / AR / LEAF).read_text()
        self.assertEqual(pristine.count(OLD), 2)
        self.assertEqual(active, pristine.replace(OLD, NEW))
        self.assertEqual(active.count(NEW), 2)
        self.assertEqual(active.count(NATIVE), 2)
        self.assertNotIn(OLD, active)

    def test_project_and_target_architecture_boundary_is_explicit(self):
        active = (ROOT / AR / LEAF).read_text()
        self.assertIn('Build configuration list for PBXProject "top"', active)
        self.assertIn('Build configuration list for PBXNativeTarget "top"', active)
        self.assertIn('Build configuration list for PBXNativeTarget "libtop"', active)
        self.assertEqual(active.count(NATIVE), 2)
        self.assertEqual(active.count(NEW), 2)
        self.assertIn("AFC4EB710F15DEA400670DE6 /* libtop.a in Frameworks */", active)
        self.assertIn("AFC4EBC70F15E69F00670DE6 /* PBXTargetDependency */", active)
        self.assertIn("AFC4EBC30F15E66E00670DE6 /* PBXTargetDependency */", active)

    def test_source_retains_powerpc_process_semantics(self):
        pid = (ROOT / AR / "pid.c").read_text()
        self.assertIn("case CPU_TYPE_POWERPC64:", pid)
        self.assertIn("case CPU_TYPE_POWERPC:", pid)
        self.assertIn("#if !defined(__ppc__) && !defined(__ppc64__)", pid)

    def test_release_and_historical_ppc_lineage(self):
        self.assertEqual(release_tag("10.5.8"), "top-39")
        for version in ("10.6","10.6.1","10.6.2","10.6.3","10.6.4","10.6.5","10.6.6","10.6.7","10.6.8"):
            self.assertEqual(release_tag(version), "top-67", version)
        plist = (ROOT / "tooling/darwinbuild/plists/9A581.plist").read_text(encoding="latin-1")
        self.assertIn('RC_ARCHS = "ppc i386";', "\n".join(plist.splitlines()[:25]))
        start = plist.index("\n\t\ttop = {")
        end = plist.index("\n\t\t};", start)
        block = plist[start:end]
        self.assertIn("version = 37;", block)
        self.assertNotIn("RC_ARCHS", block)

    def test_acceptance_and_legacy_provenance_are_bound(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["changed_leaf_paths"], [LEAF])
        self.assertEqual(m["prior_source_pr"], 113)
        self.assertFalse(m["architecture_review"]["top_target_cross_host_ppc_forced"])
        legacy = json.loads(LEGACY.read_text())
        self.assertEqual(legacy["reviewer"], "independently accepted by top-67 cumulative PowerPC source audit")
        self.assertEqual(legacy["independent_acceptance"], "docs/provenance/top-67-ppc-source-audit.md")

if __name__ == "__main__":
    unittest.main()
