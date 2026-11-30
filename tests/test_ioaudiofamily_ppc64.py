"""Source-only guard for IOAudioFamily-183.4.2 PPC/PPC64 restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
PROJECT_REL = Path("IOAudioFamily-183.4.2/IOAudioFamily.xcodeproj/project.pbxproj")
ENGINE_REL = Path("IOAudioFamily-183.4.2/IOAudioEngine.cpp")
PRISTINE_PROJECT = ROOT / "src/releases/10.6.8" / PROJECT_REL
WORKING_PROJECT = ROOT / "src/powerpc" / PROJECT_REL
PRISTINE_ENGINE = ROOT / "src/releases/10.6.8" / ENGINE_REL
WORKING_ENGINE = ROOT / "src/powerpc" / ENGINE_REL
USERCLIENT = ROOT / "src/powerpc/IOAudioFamily-183.4.2/IOAudioEngineUserClient.cpp"
PATCH = ROOT / "patches/IOAudioFamily-183.4.2-ppc-ppc64.patch"
MANIFEST = ROOT / "patches/IOAudioFamily-183.4.2-ppc-ppc64.json"

MACRO_OLD = 'ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc";'
MACRO_NEW = 'ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc ppc64";'
CORE_VALID_OLD = 'VALID_ARCHS = "x86_64 i386";'
CORE_VALID_NEW = 'VALID_ARCHS = "x86_64 i386 ppc ppc64";'
FLOAT_VALID_OLD = 'VALID_ARCHS = "x86_64 ppc i386";'
FLOAT_VALID_NEW = 'VALID_ARCHS = "x86_64 ppc ppc64 i386";'
ENDIAN_OLD = "#elif __ppc__\n"
ENDIAN_NEW = "#elif __ppc__ || __ppc64__\n"


class IOAudioFamilyPPC64Tests(unittest.TestCase):
    def test_exact_pristine_to_working_delta_and_patch(self):
        pristine_project = PRISTINE_PROJECT.read_text()
        working_project = WORKING_PROJECT.read_text()
        pristine_engine = PRISTINE_ENGINE.read_text()
        working_engine = WORKING_ENGINE.read_text()

        self.assertEqual(pristine_project.count(MACRO_OLD), 6)
        self.assertEqual(pristine_project.count(CORE_VALID_OLD), 3)
        self.assertEqual(pristine_project.count(FLOAT_VALID_OLD), 3)
        expected_project = (
            pristine_project
            .replace(MACRO_OLD, MACRO_NEW)
            .replace(CORE_VALID_OLD, CORE_VALID_NEW)
            .replace(FLOAT_VALID_OLD, FLOAT_VALID_NEW)
        )
        self.assertEqual(working_project, expected_project)

        self.assertEqual(pristine_engine.count(ENDIAN_OLD), 1)
        expected_engine = pristine_engine.replace(ENDIAN_OLD, ENDIAN_NEW, 1)
        self.assertEqual(working_engine, expected_engine)

        expected_patch = "".join(difflib.unified_diff(
            pristine_project.splitlines(keepends=True),
            working_project.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(PROJECT_REL),
            tofile="b/src/powerpc/" + str(PROJECT_REL),
        ))
        expected_patch += "".join(difflib.unified_diff(
            pristine_engine.splitlines(keepends=True),
            working_engine.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(ENGINE_REL),
            tofile="b/src/powerpc/" + str(ENGINE_REL),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "703741f7622df17bb30d594ce9035d28910ee9f5")
        self.assertEqual(manifest["upstream_commit"], "fc14055f617b5cb305463906b4fa6af210d7793f")
        self.assertEqual(manifest["predecessor_commit"], "1025b1047a70d406dbc67e8601cc5ac56391de7b")

    def test_ppc64_architecture_and_endian_contract(self):
        project = WORKING_PROJECT.read_text()
        engine = WORKING_ENGINE.read_text()
        userclient = USERCLIENT.read_text()

        self.assertEqual(project.count(MACRO_NEW), 6)
        self.assertEqual(project.count(CORE_VALID_NEW), 3)
        self.assertEqual(project.count(FLOAT_VALID_NEW), 3)
        self.assertIn(ENDIAN_NEW.strip(), engine)
        self.assertIn("kIOAudioStreamByteOrderBigEndian", engine)

        self.assertGreaterEqual(engine.count("#if __LP64__"), 5)
        self.assertGreaterEqual(userclient.count("#if __LP64__"), 5)
        self.assertIn("result = ((arg & 0xFF) << 24)", userclient)
        self.assertIn("#if __i386__ || __x86_64__", userclient)


if __name__ == "__main__":
    unittest.main()
