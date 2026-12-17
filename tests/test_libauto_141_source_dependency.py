"""Source/build-policy contract for Snow libauto-141 PPC32 restoration."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "src/releases/10.6/libauto-141"
ACTIVE = ROOT / "src/powerpc/libauto-141"
MANIFEST = ROOT / "patches/libauto-141-libsystem-ppc32.json"
PATCH = ROOT / "patches/libauto-141-libsystem-ppc32.patch"
GATE = ROOT / "tools/native-libauto-141-ppc-build.sh"

PRISTINE_TREE = "af6613690cde12aba7da82927ba2c694045f5339"
ACTIVE_TREE = "46bec58da4fe340da48f16cd1e0e4a7acc72c883"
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


class Libauto141DependencyTests(unittest.TestCase):
    def test_pristine_and_active_tree_identities(self):
        self.assertEqual(
            git_output("rev-parse", "HEAD:src/releases/10.6/libauto-141"),
            PRISTINE_TREE,
        )
        self.assertEqual(
            git_output("rev-parse", "HEAD:src/powerpc/libauto-141"),
            ACTIVE_TREE,
        )
        release = tree_blobs("HEAD:src/releases/10.6/libauto-141")
        active = tree_blobs("HEAD:src/powerpc/libauto-141")
        self.assertEqual(set(release), set(active))
        changed = {path for path in active if active[path] != release[path]}
        self.assertEqual(changed, {PROJECT})

    def test_libsystem_static_gc_target_restores_ppc32_only(self):
        project = (ACTIVE / PROJECT).read_text(encoding="utf-8")
        debug = config_block(project, "B32408E70F142212006C44EB")
        release = config_block(project, "B32408E80F142212006C44EB")
        for block in (debug, release):
            self.assertIn("\n\t\t\t\t\tppc,", block)
            self.assertNotIn("ppc64", block)
            self.assertIn("PRODUCT_NAME = auto;", block)

        self.assertIn(
            "target = B35EC8C70F1FF2B700443BD1 /* compatibility shim dylib */;",
            project,
        )
        self.assertIn(
            "target = B32408E50F142211006C44EB /* libauto.a */;",
            project,
        )
        self.assertIn('name = LibSystem;', project)

    def test_ppc_runtime_paths_remain_in_source(self):
        config = (ACTIVE / "AutoConfiguration.h").read_text(encoding="utf-8")
        defs = (ACTIVE / "AutoDefs.h").read_text(encoding="utf-8")
        thread = (ACTIVE / "AutoThread.cpp").read_text(encoding="utf-8")
        util = (ACTIVE / "auto_impl_utilities.c").read_text(encoding="utf-8")
        self.assertIn("__ppc64__", config)
        self.assertIn("#elif defined(__ppc__)", defs)
        self.assertIn("#elif defined(__ppc64__)", defs)
        self.assertIn("#elif defined(__ppc__)", thread)
        self.assertIn("#elif defined(__ppc64__)", thread)
        self.assertIn("#if defined(__ppc__)", util)
        self.assertIn("#elif defined(__ppc64__)", util)

    def test_dstools_has_concrete_gc_consumer(self):
        project = (
            ROOT / "src/powerpc/DSTools-134/DSTools.xcodeproj/project.pbxproj"
        ).read_text(encoding="utf-8")
        self.assertGreaterEqual(project.count("GCC_ENABLE_OBJC_GC = YES;"), 3)
        self.assertIn("PRODUCT_NAME = DSObjCWrappers;", project)
        self.assertIn('VALID_ARCHS = "x86_64 ppc i386 ppc64";', project)

    def test_predecessor_and_patch_replay_are_locked(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        pred = manifest["predecessor_evidence"]
        self.assertEqual(
            pred["archive_sha256"],
            "7c4bd3624b3d8fb02bffe8c8eafa2f6f6d43dc5a81885f552726cc0b11bcc1d4",
        )
        self.assertEqual(manifest["architecture_scope"]["restored"], ["ppc"])
        self.assertEqual(
            manifest["architecture_scope"]["explicitly_not_restored"], ["ppc64"]
        )
        subprocess.check_call(
            [
                "git",
                "apply",
                "--check",
                "--directory=src/releases/10.6/libauto-141",
                str(PATCH),
            ],
            cwd=str(ROOT),
        )

    def test_native_gate_is_compile_link_only(self):
        gate = GATE.read_text(encoding="utf-8")
        for token in (
            "NATIVE_LIBAUTO_141_PPC_BUILD",
            "-target LibSystem",
            "ARCHS=ppc",
            "VALID_ARCHS=ppc",
            "libauto.a",
            "libauto.dylib",
            "NATIVE_LIBAUTO_141_PPC_BUILD_PASS",
        ):
            self.assertIn(token, gate)
        for forbidden in ("kextload", "kextutil", "kmutil", "launchctl", "open "):
            self.assertNotIn(forbidden, gate)


if __name__ == "__main__":
    unittest.main()
