"""Exact-source/build-policy contract for Snow libauto-141.2 PPC32 restoration."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD_RELEASE = ROOT / "src/releases/10.6/libauto-141"
DONOR = ROOT / "historical/donors/libauto-141.2"
ACTIVE = ROOT / "src/powerpc/libauto-141.2"
MANIFEST = ROOT / "patches/libauto-141.2-libsystem-ppc32.json"
PATCH = ROOT / "patches/libauto-141.2-libsystem-ppc32.patch"
GATE = ROOT / "tools/native-libauto-141.2-ppc-build.sh"

OLD_RELEASE_TREE = "af6613690cde12aba7da82927ba2c694045f5339"
PRISTINE_TREE = "67b88e8ab6dbdf598a68347e6c7d43d46f1aa3f8"
ACTIVE_TREE = "67e0ce4271b18296433a1488267d64e9478aad5f"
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


class Libauto1412DependencyTests(unittest.TestCase):
    def test_exact_archive_donor_and_active_tree_identities(self):
        self.assertEqual(git_output("rev-parse", "HEAD:historical/donors/libauto-141.2"), PRISTINE_TREE)
        self.assertEqual(git_output("rev-parse", "HEAD:src/powerpc/libauto-141.2"), ACTIVE_TREE)
        self.assertEqual(git_output("rev-parse", "HEAD:src/releases/10.6/libauto-141"), OLD_RELEASE_TREE)

        donor = tree_blobs("HEAD:historical/donors/libauto-141.2")
        active = tree_blobs("HEAD:src/powerpc/libauto-141.2")
        self.assertEqual(set(donor), set(active))
        self.assertEqual(len(donor), 115)
        self.assertEqual({p for p in active if active[p] != donor[p]}, {PROJECT})
        self.assertFalse((ROOT / "src/powerpc/libauto-141").exists())

    def test_archive_provenance_is_locked(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["archive"]["sha256"], "8b2be345f1959fb79bacca16a7907d53eaa2bdb9ff0563bf9bbdcdc16ef067fb")
        self.assertEqual(manifest["archive"]["git_tree_from_exact_archive"], PRISTINE_TREE)
        self.assertEqual(manifest["archive"]["file_count"], 115)
        self.assertIn("web.archive.org", manifest["archive"]["url"])
        self.assertEqual(manifest["supersedes_interim"]["release_tree_sha"], OLD_RELEASE_TREE)

    def test_libsystem_static_gc_target_restores_ppc32_only(self):
        project = (ACTIVE / PROJECT).read_text(encoding="utf-8")
        for ident in ("B32408E70F142212006C44EB", "B32408E80F142212006C44EB"):
            block = config_block(project, ident)
            self.assertIn("\n\t\t\t\t\tppc,", block)
            self.assertNotIn("ppc64", block)
            self.assertIn("PRODUCT_NAME = auto;", block)

        self.assertIn("target = B35EC8C70F1FF2B700443BD1 /* compatibility shim dylib */;", project)
        self.assertIn("target = B32408E50F142211006C44EB /* libauto.a */;", project)
        self.assertIn("name = LibSystem;", project)

    def test_ppc_runtime_paths_remain_in_exact_141_2(self):
        config = (ACTIVE / "AutoConfiguration.h").read_text(encoding="utf-8")
        defs = (ACTIVE / "AutoDefs.h").read_text(encoding="utf-8")
        thread = (ACTIVE / "AutoThread.cpp").read_text(encoding="utf-8")
        util = (ACTIVE / "auto_impl_utilities.c").read_text(encoding="utf-8")
        self.assertIn("__ppc64__", config)
        self.assertIn("#if defined(__ppc__)", defs)
        self.assertIn("#elif defined(__ppc64__)", defs)
        self.assertIn("#elif defined(__ppc__)", thread)
        self.assertIn("#elif defined(__ppc64__)", thread)
        self.assertIn("#if defined(__ppc__)", util)
        self.assertIn("#elif defined(__ppc64__)", util)

    def test_dstools_remains_concrete_gc_consumer(self):
        project = (
            ROOT / "src/powerpc/DSTools-134/DSTools.xcodeproj/project.pbxproj"
        ).read_text(encoding="utf-8")
        self.assertGreaterEqual(project.count("GCC_ENABLE_OBJC_GC = YES;"), 3)
        self.assertIn("PRODUCT_NAME = DSObjCWrappers;", project)
        self.assertIn('VALID_ARCHS = "x86_64 ppc i386 ppc64";', project)

    def test_patch_replays_on_exact_141_2_donor(self):
        subprocess.check_call(
            ["git", "apply", "--check", "--directory=historical/donors/libauto-141.2", str(PATCH)],
            cwd=str(ROOT),
        )

    def test_native_gate_is_compile_link_only(self):
        gate = GATE.read_text(encoding="utf-8")
        for token in (
            "NATIVE_LIBAUTO_141_2_PPC_BUILD",
            "-target LibSystem",
            "ARCHS=ppc",
            "VALID_ARCHS=ppc",
            "libauto.a",
            "libauto.dylib",
            "NATIVE_LIBAUTO_141_2_PPC_BUILD_PASS",
        ):
            self.assertIn(token, gate)
        for forbidden in ("kextload", "kextutil", "kmutil", "launchctl"):
            self.assertNotIn(forbidden, gate)


if __name__ == "__main__":
    unittest.main()
