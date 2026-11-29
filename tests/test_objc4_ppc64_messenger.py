"""Source-only guard for the Snow Leopard objc4 PPC64 messenger restoration."""

import difflib
import hashlib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
COMPONENT = "objc4-437.3"
PROJECT_REL = Path(COMPONENT) / "objc.xcodeproj/project.pbxproj"
PRISTINE_PROJECT = ROOT / "src/releases/10.6.8" / PROJECT_REL
WORKING_PROJECT = ROOT / "src/powerpc" / PROJECT_REL
MESSENGER = ROOT / "src/powerpc" / COMPONENT / "runtime/Messengers.subproj/objc-msg-ppc64.s"
CACHE = ROOT / "src/powerpc" / COMPONENT / "runtime/objc-cache.m"
CONFIG = ROOT / "src/powerpc" / COMPONENT / "runtime/objc-config.h"
RTP = ROOT / "src/powerpc" / COMPONENT / "runtime/objc-rtp.m"
AUTO_PPC64 = ROOT / "src/powerpc" / COMPONENT / "runtime/Auto.subproj/objc-auto-ppc64.s"
PRIVATE = ROOT / "src/powerpc" / COMPONENT / "runtime/objc-private.h"
GCC_ACT = ROOT / "src/powerpc/gcc-5646/gcc/objc/objc-act.c"
GCC_TEST = ROOT / "src/powerpc/gcc-5646/gcc/testsuite/objc.dg/objc2-sendsuper_msg.m"
ADAPT_PATCH = ROOT / "patches/objc4-437.3-ppc64-messenger-from-objc4-371.2.patch"
PROJECT_PATCH = ROOT / "patches/objc4-437.3-ppc64-project.patch"
MANIFEST = ROOT / "patches/objc4-437.3-ppc64-messenger.json"

BUILD_ID = "C0FFEE640000000000000001"
REF_ID = "C0FFEE640000000000000002"


def git_blob_sha(data):
    if isinstance(data, str):
        data = data.encode()
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


class Objc4PPC64MessengerTests(unittest.TestCase):
    def test_target_and_donor_identities_are_pinned(self):
        manifest = json.loads(MANIFEST.read_text())

        pristine = PRISTINE_PROJECT.read_bytes()
        self.assertEqual(
            git_blob_sha(pristine),
            "d7aa9389d608e03f3a1b676107d57cd7207b6d72",
        )
        self.assertEqual(
            manifest["source_tree_sha"],
            "c3b040475df791419f59d6f3b50f918d5744c107",
        )
        self.assertEqual(
            manifest["upstream_commit"],
            "a7739f90bf3ecdc3b74cb41affd0d50bc4d6ff06",
        )
        self.assertEqual(manifest["donor_tag"], "objc4-371.2")
        self.assertEqual(
            manifest["donor_commit"],
            "aff89c23fdcfae5566dc64174e3fbbf01e587a07",
        )
        self.assertEqual(
            manifest["donor_source_blob_sha"],
            "9f24607a29df9793832d7ba91b132672d12f2e59",
        )
        self.assertEqual(
            git_blob_sha(MESSENGER.read_bytes()),
            "e20f3a70338fd0772aab4563f09c063403de4d98",
        )
        self.assertEqual(
            git_blob_sha(ADAPT_PATCH.read_bytes()),
            "8a7afb11605f030004c672051cc2f7717aced825",
        )

    def test_project_is_exact_pristine_delta(self):
        pristine = PRISTINE_PROJECT.read_text()
        expected = pristine

        build_needle = (
            "\t\t830F2A760D737FB900392440 /* objc-msg-ppc.s in Sources */ = "
            "{isa = PBXBuildFile; fileRef = 830F2A6B0D737FB800392440 "
            "/* objc-msg-ppc.s */; };\n"
        )
        build_line = (
            "\t\t" + BUILD_ID + " /* objc-msg-ppc64.s in Sources */ = "
            "{isa = PBXBuildFile; fileRef = " + REF_ID +
            " /* objc-msg-ppc64.s */; };\n"
        )
        ref_needle = (
            "\t\t830F2A6B0D737FB800392440 /* objc-msg-ppc.s */ = "
            "{isa = PBXFileReference; fileEncoding = 4; "
            "lastKnownFileType = sourcecode.asm; name = \"objc-msg-ppc.s\"; "
            "path = \"runtime/Messengers.subproj/objc-msg-ppc.s\"; "
            "sourceTree = \"<group>\"; };\n"
        )
        ref_line = (
            "\t\t" + REF_ID + " /* objc-msg-ppc64.s */ = "
            "{isa = PBXFileReference; fileEncoding = 4; "
            "lastKnownFileType = sourcecode.asm; name = \"objc-msg-ppc64.s\"; "
            "path = \"runtime/Messengers.subproj/objc-msg-ppc64.s\"; "
            "sourceTree = \"<group>\"; };\n"
        )
        group_needle = "\t\t\t\t830F2A6B0D737FB800392440 /* objc-msg-ppc.s */,\n"
        group_line = "\t\t\t\t" + REF_ID + " /* objc-msg-ppc64.s */,\n"
        source_needle = (
            "\t\t\t\t830F2A760D737FB900392440 "
            "/* objc-msg-ppc.s in Sources */,\n"
        )
        source_line = (
            "\t\t\t\t" + BUILD_ID +
            " /* objc-msg-ppc64.s in Sources */,\n"
        )
        arch_old = (
            "\t\t\t\tARCHS = (\n"
            "\t\t\t\t\ti386,\n"
            "\t\t\t\t\tx86_64,\n"
            "\t\t\t\t\tppc,\n"
            "\t\t\t\t);"
        )
        arch_new = (
            "\t\t\t\tARCHS = (\n"
            "\t\t\t\t\ti386,\n"
            "\t\t\t\t\tx86_64,\n"
            "\t\t\t\t\tppc,\n"
            "\t\t\t\t\tppc64,\n"
            "\t\t\t\t);"
        )

        self.assertEqual(expected.count(build_needle), 1)
        self.assertEqual(expected.count(ref_needle), 1)
        self.assertEqual(expected.count(group_needle), 1)
        self.assertEqual(expected.count(source_needle), 1)
        self.assertEqual(expected.count(arch_old), 2)

        expected = expected.replace(build_needle, build_needle + build_line, 1)
        expected = expected.replace(ref_needle, ref_needle + ref_line, 1)
        expected = expected.replace(group_needle, group_needle + group_line, 1)
        expected = expected.replace(source_needle, source_needle + source_line, 1)
        expected = expected.replace(arch_old, arch_new)

        working = WORKING_PROJECT.read_text()
        self.assertEqual(working, expected)
        self.assertEqual(
            git_blob_sha(working),
            "5cf9a91ce23aee67004b7f9ed9f5cae9d3c033e1",
        )

        expected_patch = "".join(difflib.unified_diff(
            pristine.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(PROJECT_REL),
            tofile="b/src/powerpc/" + str(PROJECT_REL),
        ))
        self.assertEqual(PROJECT_PATCH.read_text(), expected_patch)
        self.assertEqual(
            git_blob_sha(PROJECT_PATCH.read_bytes()),
            "5f68da2528b0178dc96804c1410d2196226e5071",
        )

    def test_snow_cache_and_forwarding_contracts(self):
        messenger = MESSENGER.read_text()
        cache = CACHE.read_text()
        private = PRIVATE.read_text()

        self.assertIn("uintptr_t mask;", cache)
        self.assertIn("uintptr_t occupied;", cache)
        self.assertIn("cache_entry *buckets[1];", cache)
        self.assertIn("unsigned int missCount;", cache)
        self.assertIn("entry->imp == &_objc_msgForward_internal", cache)

        self.assertIn("#define MASK             0", messenger)
        self.assertIn("#define OCCUPIED         8", messenger)
        self.assertIn("#define BUCKETS          16", messenger)
        self.assertIn("ld      r11,MASK(r2)", messenger)
        self.assertNotIn("lwz     r11,MASK(r2)", messenger)
        self.assertGreaterEqual(messenger.count("sldi    r9,r9,3"), 2)
        self.assertIn("lwz     r9,missCount(r11)", messenger)
        self.assertIn("stw     r9,missCount(r11)", messenger)

        self.assertIn("ENTRY __objc_msgForward", messenger)
        self.assertIn("ENTRY __objc_msgForward_stret", messenger)
        self.assertIn("ENTRY __objc_msgForward_internal", messenger)
        self.assertIn("li      r3, 1", messenger)
        self.assertIn(
            "extern id _objc_msgForward_internal(id self, SEL sel, ...);",
            private,
        )

    def test_ppc64_fixup_rtp_and_project_surface(self):
        messenger = MESSENGER.read_text()
        config = CONFIG.read_text()
        rtp = RTP.read_text()
        project = WORKING_PROJECT.read_text()
        gcc_act = GCC_ACT.read_text()
        gcc_test = GCC_TEST.read_text()

        for symbol in (
            "ENTRY _objc_msgSend_fixup",
            "ENTRY _objc_msgSend_fixedup",
            "ENTRY _objc_msgSend_stret_fixup",
            "ENTRY _objc_msgSend_stret_fixedup",
            "ENTRY _objc_msgSendSuper2_fixup",
            "ENTRY _objc_msgSendSuper2_fixedup",
            "ENTRY _objc_msgSendSuper2_stret_fixup",
            "ENTRY _objc_msgSendSuper2_stret_fixedup",
        ):
            self.assertIn(symbol, messenger)

        self.assertIn(
            "#if defined(NO_FIXUP)  ||  defined(__ppc64__)",
            config,
        )
        self.assertIn("#   define NO_VTABLE 1", config)
        self.assertIn("#elif defined(__ppc64__)", rtp)
        self.assertIn("const unsigned op_sldi_r11", rtp)

        self.assertIn(
            'builtin_function ("objc_msgSendSuper2_fixup"',
            gcc_act,
        )
        self.assertIn(
            "message_func_decl = umsg_id_super2_fixup_decl;",
            gcc_act,
        )
        self.assertIn('-m64 -mmacosx-version-min=10.6', gcc_test)

        self.assertIn("objc-msg-ppc64.s in Sources", project)
        self.assertEqual(project.count("\t\t\t\t\tppc64,"), 2)
        self.assertIn("OTHER_LDFLAGS[arch=ppc64]", project)

        auto_ppc64 = AUTO_PPC64.read_text()
        self.assertIn("ppc64 version needs to be implemented", auto_ppc64)

    def test_donor_adaptation_patch_is_narrow_and_pinned(self):
        patch = ADAPT_PATCH.read_text()
        self.assertEqual(patch.count("@@ -"), 8)
        self.assertIn("-#define OCCUPIED         4", patch)
        self.assertIn("+#define OCCUPIED         8", patch)
        self.assertIn("-#define BUCKETS          8", patch)
        self.assertIn("+#define BUCKETS          16", patch)
        self.assertIn("-\tlwz     r11,MASK(r2)", patch)
        self.assertIn("+\tld      r11,MASK(r2)", patch)
        self.assertIn("+\tENTRY __objc_msgForward_internal", patch)
        self.assertIn("+    li      r3, 1", patch)
        self.assertNotIn("objc-msg-x86_64.s", patch)


if __name__ == "__main__":
    unittest.main()
