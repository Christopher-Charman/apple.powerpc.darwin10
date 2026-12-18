"""PPC64 source/build-policy closure for exact Snow libauto-141.2."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DONOR = ROOT / "historical/donors/libauto-141.2"
ACTIVE = ROOT / "src/powerpc/libauto-141.2"
MANIFEST = ROOT / "patches/libauto-141.2-libsystem-ppc64.json"
PATCH = ROOT / "patches/libauto-141.2-libsystem-ppc64.patch"
PPC32_MANIFEST = ROOT / "patches/libauto-141.2-libsystem-ppc32.json"
GATE = ROOT / "tools/native-libauto-141.2-ppc64-build.sh"

PRISTINE_TREE = "67b88e8ab6dbdf598a68347e6c7d43d46f1aa3f8"
PPC32_TREE = "67e0ce4271b18296433a1488267d64e9478aad5f"
ACTIVE_TREE = "75246298197b90146f0e93db3bcc01c71b6f0e5d"
PROJECT = "auto.xcodeproj/project.pbxproj"


def git_output(*args):
    return subprocess.check_output(
        ["git", *args], cwd=str(ROOT), universal_newlines=True
    ).strip()


def tree_blobs(treeish):
    result = {}
    for line in git_output("ls-tree", "-r", treeish).splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[name] = (mode, sha)
    return result


def config_block(project, config_id):
    start = project.index("\t\t" + config_id + " /*")
    end = project.index("\n\t\t};", start) + len("\n\t\t};")
    return project[start:end]


class Libauto1412PPC64Tests(unittest.TestCase):
    def test_exact_donor_and_cumulative_active_tree(self):
        self.assertEqual(
            git_output("rev-parse", "HEAD:historical/donors/libauto-141.2"),
            PRISTINE_TREE,
        )
        self.assertEqual(
            git_output("rev-parse", "HEAD:src/powerpc/libauto-141.2"),
            ACTIVE_TREE,
        )
        donor = tree_blobs("HEAD:historical/donors/libauto-141.2")
        active = tree_blobs("HEAD:src/powerpc/libauto-141.2")
        self.assertEqual(set(donor), set(active))
        self.assertEqual({p for p in active if active[p] != donor[p]}, {PROJECT})

    def test_four_relevant_architecture_lists_restore_ppc64(self):
        project = (ACTIVE / PROJECT).read_text(encoding="utf-8")
        for ident in (
            "39B520070957B18600E999B7",
            "39B520080957B18600E999B7",
            "B32408E70F142212006C44EB",
            "B32408E80F142212006C44EB",
        ):
            block = config_block(project, ident)
            self.assertIn("\n\t\t\t\t\tppc,", block)
            self.assertIn("\n\t\t\t\t\tppc64,", block)

        for ident in ("B35EC8CC0F1FF2B900443BD1", "B35EC8CD0F1FF2B900443BD1"):
            self.assertNotIn("ARCHS =", config_block(project, ident))
        self.assertIn(
            "target = B35EC8C70F1FF2B700443BD1 /* compatibility shim dylib */;",
            project,
        )
        self.assertIn(
            "target = B32408E50F142211006C44EB /* libauto.a */;",
            project,
        )
        self.assertIn("name = LibSystem;", project)

    def test_explicit_ppc64_implementation_paths_remain_present(self):
        config = (ACTIVE / "AutoConfiguration.h").read_text(encoding="utf-8")
        defs = (ACTIVE / "AutoDefs.h").read_text(encoding="utf-8")
        thread = (ACTIVE / "AutoThread.cpp").read_text(encoding="utf-8")
        util = (ACTIVE / "auto_impl_utilities.c").read_text(encoding="utf-8")
        scanner = (ACTIVE / "AutoMemoryScanner.cpp").read_text(encoding="utf-8")

        self.assertIn("#if defined(__ppc64__) || defined(__x86_64__)", config)
        for token in ("cntlzd", "ldarx", "cmpd", "stdcx."):
            self.assertIn(token, defs)
        for token in (
            "ppc_thread_state64_t",
            "PPC_THREAD_STATE64_COUNT",
            "PPC_THREAD_STATE64",
        ):
            self.assertIn(token, thread)
        self.assertIn("#elif defined(__ppc64__)", util)
        self.assertIn('__asm__ volatile ("ld r3, 0(r1)"', util)
        self.assertIn("#if defined(__ppc__)", scanner)
        self.assertNotIn("#if defined(__ppc__) || defined(__ppc64__)", scanner)

    def test_predecessor_and_acceptance_lineage_are_pinned(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["immutable_donor_tree_sha"], PRISTINE_TREE)
        self.assertEqual(manifest["prior_ppc32_acceptance_tree_sha"], PPC32_TREE)
        self.assertEqual(manifest["active_tree_sha"], ACTIVE_TREE)
        self.assertEqual(manifest["architecture_scope"]["restored"], ["ppc", "ppc64"])
        predecessor = manifest["predecessor_evidence"]
        self.assertEqual(predecessor["project"], "autozone-77.1")
        self.assertEqual(
            predecessor["mirror_commit"],
            "1e04cdbb5f9fd362558803c03d9c3815f9df8a9c",
        )
        self.assertIn("ppc64", predecessor["demonstrated_policy"])

        old = json.loads(PPC32_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(old["active_tree_sha"], PPC32_TREE)
        self.assertEqual(old["architecture_scope"]["restored"], ["ppc"])
        self.assertEqual(old["architecture_scope"]["explicitly_not_restored"], ["ppc64"])

    def test_source_graph_pin_tracks_cumulative_tree(self):
        graph = (ROOT / "tools/verify_source_graph.py").read_text(encoding="utf-8")
        self.assertIn(
            "'src/powerpc/libauto-141.2': ('" + ACTIVE_TREE + "', 115),",
            graph,
        )

    def test_cumulative_patch_replays_on_exact_donor(self):
        subprocess.check_call(
            [
                "git",
                "apply",
                "--check",
                "--directory=historical/donors/libauto-141.2",
                str(PATCH),
            ],
            cwd=str(ROOT),
        )

    def test_native_gate_is_ppc64_compile_link_only(self):
        gate = GATE.read_text(encoding="utf-8")
        for token in (
            "NATIVE_LIBAUTO_141_2_PPC64_BUILD",
            "-target LibSystem",
            "ARCHS=ppc64",
            "VALID_ARCHS=ppc64",
            "libauto.a",
            "libauto.dylib",
            'is architecture: ppc64',
            "NATIVE_LIBAUTO_141_2_PPC64_BUILD_PASS",
        ):
            self.assertIn(token, gate)
        for forbidden in ("kextload", "kextutil", "kmutil", "launchctl"):
            self.assertNotIn(forbidden, gate)


if __name__ == "__main__":
    unittest.main()
