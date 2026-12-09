"""Cumulative source audit for Tcl-87 PowerPC architecture restoration."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/tcl-87"
RR = "src/releases/10.6.8/tcl-87"
PROJECT = "tcl/tcl/macosx/Tcl.xcodeproj/project.pbxproj"
ACTIVE_TREE = "757fe445778d557bca0e81817c80215cb928bc77"
PRISTINE_TREE = "8f3ae7a14805d0e2d0013aa87b443183fc49b719"
ACTIVE_PROJECT = "e20042943dce8edd9159242d235c4f58d8674e14"
PRISTINE_PROJECT = "f9ce5a56b6560062dc51116ea003dfe5b39ed54b"
OLD = '\\t\\t\\t\\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
NEW = '\\t\\t\\t\\tARCHS = "i386 x86_64 ppc ppc64";'
CFLAGS = '\\t\\t\\t\\tCFLAGS = "-arch i386 -arch x86_64 -arch ppc -arch ppc64 $(CFLAGS)";'
MANIFEST = ROOT / "patches/tcl-87-ppc-source-audit.json"
LEGACY = ROOT / "patches/tcl-87-universal-ppc-arch.json"

def g(*args):
    return subprocess.check_output(["git"] + list(args), cwd=str(ROOT), universal_newlines=True).strip()

class Tcl87PPCSourceAudit(unittest.TestCase):
    def test_exact_cumulative_tree_delta(self):
        self.assertEqual(g("rev-parse", "HEAD:" + RR), PRISTINE_TREE)
        self.assertEqual(g("rev-parse", "HEAD:" + AR), ACTIVE_TREE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR + "/" + PROJECT), PRISTINE_PROJECT)
        self.assertEqual(g("rev-parse", "HEAD:" + AR + "/" + PROJECT), ACTIVE_PROJECT)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), PROJECT)

    def test_five_universal_architecture_restorations_are_exact(self):
        pristine = (ROOT / RR / PROJECT).read_text()
        active = (ROOT / AR / PROJECT).read_text()
        self.assertEqual(pristine.count(OLD), 5)
        self.assertEqual(pristine.count(CFLAGS), 5)
        self.assertEqual(active, pristine.replace(OLD, NEW))
        self.assertEqual(active.count(NEW), 5)
        self.assertEqual(active.count(CFLAGS), 5)
        self.assertNotIn(OLD, active)
        self.assertGreaterEqual(active.count("ARCHS = ppc;"), 2)

    def test_acceptance_and_legacy_provenance_are_bound(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["active_tree_sha"], ACTIVE_TREE)
        self.assertEqual(m["release_tree_sha"], PRISTINE_TREE)
        self.assertEqual(m["changed_paths"], [PROJECT])
        self.assertEqual(m["architecture_review"]["release_universal_configurations"], 5)
        self.assertTrue(m["architecture_review"]["matching_explicit_cflags"])
        legacy = json.loads(LEGACY.read_text())
        self.assertEqual(
            legacy["reviewer"],
            "independently accepted by tcl-87 cumulative PowerPC source audit",
        )
        self.assertEqual(
            legacy["independent_acceptance"],
            "docs/provenance/tcl-87-ppc-source-audit.md",
        )

if __name__ == "__main__":
    unittest.main()
