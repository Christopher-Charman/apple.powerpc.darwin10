"""Cumulative source audit for zlib-23.4 PPC32/PPC64 Release restoration."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/zlib-23.4"
RR = "src/releases/10.6.8/zlib-23.4"
TREE_ACTIVE = "063cbbd5cf45ecbfc80f5d076e04ecee89f0f67d"
TREE_RELEASE = "8629af342e92903696cb2748281e70dff1905f93"
LEAF = "zlib.xcodeproj/project.pbxproj"
PROJECT_ACTIVE = "944fa603a9872b72f986c8e5e61179cbcfc6a8ab"
PROJECT_RELEASE = "f54fcc6d636f89cf40a90bc59f28152b9a5f58fa"
OLD = 'ARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
NEW = 'ARCHS = "ppc ppc64";'
MANIFEST = ROOT / "patches/zlib-23.4-ppc-source-audit.json"
LEGACY = ROOT / "patches/zlib-23.4-ppc-release-arch.json"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "zlib"]
    if len(matches) != 1:
        raise AssertionError("expected one zlib entry in " + version)
    return matches[0]["tag"]

class Zlib234PPCSourceAudit(unittest.TestCase):
    def test_exact_cumulative_tree_delta(self):
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE_ACTIVE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE_RELEASE)
        self.assertEqual(g("rev-parse", "HEAD:" + AR + "/" + LEAF), PROJECT_ACTIVE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR + "/" + LEAF), PROJECT_RELEASE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), LEAF)
        self.assertEqual(len(g("ls-tree", "-r", "-t", "HEAD:" + AR).splitlines()), 249)
        self.assertEqual(len(g("ls-tree", "-r", "HEAD:" + AR).splitlines()), 212)
        self.assertEqual(len(g("ls-tree", "-r", "-t", "HEAD:" + RR).splitlines()), 249)
        self.assertEqual(len(g("ls-tree", "-r", "HEAD:" + RR).splitlines()), 212)

    def test_delta_is_exact_ppc32_ppc64_release_restoration(self):
        pristine = (ROOT / RR / LEAF).read_text()
        active = (ROOT / AR / LEAF).read_text()
        self.assertEqual(pristine.count(OLD), 1)
        self.assertEqual(active, pristine.replace(OLD, NEW, 1))
        self.assertEqual(active.count(NEW), 1)
        self.assertNotIn(OLD, active)

    def test_release_lineage(self):
        for n in range(1, 9):
            self.assertEqual(release_tag(f"10.5.{n}"), "zlib-18")
        self.assertEqual(release_tag("10.6"), "zlib-22")
        self.assertEqual(release_tag("10.6.1"), "zlib-22")
        self.assertEqual(release_tag("10.6.2"), "zlib-22")
        self.assertEqual(release_tag("10.6.3"), "zlib-23.0.1")
        for n in range(4, 9):
            self.assertEqual(release_tag(f"10.6.{n}"), "zlib-23.4")

    def test_portable_source_and_existing_ppc_makefile_route(self):
        wrapper = (ROOT / RR / "Makefile").read_text()
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/GNUSource.make", wrapper)

        zmake = (ROOT / RR / "zlib/Makefile").read_text()
        self.assertIn("-arch ppc -arch i386 -arch x86_64", zmake)
        self.assertIn("CFLAGS=-arch ppc -arch i386 -arch x86_64", zmake)
        self.assertIn("LDSHARED=gcc -arch ppc -arch i386 -arch x86_64", zmake)

        source_files = [
            "zlib/adler32.c", "zlib/compress.c", "zlib/crc32.c",
            "zlib/deflate.c", "zlib/inffast.c", "zlib/inflate.c",
            "zlib/inftrees.c", "zlib/trees.c", "zlib/uncompr.c", "zlib/zutil.c",
        ]
        joined = "\n".join((ROOT / RR / p).read_text(errors="replace") for p in source_files)
        for token in ("__ppc__", "__ppc64__", "__i386__", "__x86_64__", "WORDS_BIGENDIAN", "BYTE_ORDER"):
            self.assertNotIn(token, joined)

    def test_acceptance_binds_historical_pr111(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["prior_source_prs"], [111, 414])
        self.assertEqual(m["changed_leaf_paths"], [LEAF])
        self.assertIn("PPC64 width restoration", m["mutation"])
        self.assertEqual(m["architecture_review"]["xcode_release_ppc32_restoration_count"], 1)
        self.assertEqual(m["architecture_review"]["xcode_release_ppc64_restoration_count"], 1)
        self.assertEqual(m["architecture_review"]["final_xcode_archs"], ["ppc", "ppc64"])
        self.assertTrue(m["architecture_review"]["leopard_zlib18_explicit_ppc64_precedent"])
        self.assertTrue(m["architecture_review"]["arm_optimized_paths_are_architecture_guarded"])

        legacy = json.loads(LEGACY.read_text())
        self.assertEqual(
            legacy["reviewer"],
            "independently accepted by zlib-23.4 cumulative PowerPC source audit",
        )
        self.assertEqual(
            legacy["independent_acceptance"],
            "docs/provenance/zlib-23.4-ppc-source-audit.md",
        )

if __name__ == "__main__":
    unittest.main()
