"""Source-only guard for the dtrace-78 PowerPC Scanalyzer restoration."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
WORKING = ROOT / "src/powerpc/dtrace-78"
PRISTINE = ROOT / "src/releases/10.6.8/dtrace-78"
PROJECT = WORKING / "dtrace.xcodeproj/project.pbxproj"
MANIFEST = ROOT / "patches/dtrace-78-ppc-scanalyzer.json"
PATCH = ROOT / "patches/dtrace-78-ppc-scanalyzer.patch"


def git_blob_sha(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


class DTracePPCScanalyzerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST.read_text())
        cls.project = PROJECT.read_text()

    def test_official_source_and_donor_pins(self):
        self.assertEqual(
            self.manifest["source_tree_sha"],
            "d527587ed4a94eae4ecce9ad005d5cbeab3b9f20",
        )
        self.assertEqual(
            self.manifest["upstream_commit"],
            "c8b7c37bb70a599d0f5d4ef7c839eed256dabd1b",
        )
        self.assertEqual(self.manifest["donor_tag"], "dtrace-48.1")
        self.assertEqual(
            self.manifest["donor_commit"],
            "cbd060d9143f5f9164b4d1fc772a900ad3b5342d",
        )


    def test_canonical_patch_matches_complete_pristine_to_working_delta(self):
        modified = ("head/arch.h", "dtrace.xcodeproj/project.pbxproj")
        added = tuple(self.manifest["donor_files"].keys())
        parts = []

        for relative in modified:
            pristine = (PRISTINE / relative).read_text().splitlines(keepends=True)
            working = (WORKING / relative).read_text().splitlines(keepends=True)
            parts.append("".join(difflib.unified_diff(
                pristine,
                working,
                fromfile="a/src/powerpc/dtrace-78/" + relative,
                tofile="b/src/powerpc/dtrace-78/" + relative,
            )))

        for relative in added:
            working = (WORKING / relative).read_text().splitlines(keepends=True)
            parts.append("".join(difflib.unified_diff(
                [],
                working,
                fromfile="/dev/null",
                tofile="b/src/powerpc/dtrace-78/" + relative,
            )))

        expected = "".join(parts)
        actual = PATCH.read_text()
        self.assertEqual(actual, expected)
        self.assertEqual(len(actual.encode()), self.manifest["patch_size_bytes"])
        self.assertEqual(
            hashlib.sha256(actual.encode()).hexdigest(),
            self.manifest["patch_sha256"],
        )

    def test_all_donor_files_match_pinned_apple_blobs(self):
        donor_files = self.manifest["donor_files"]
        self.assertEqual(len(donor_files), 15)
        for relative, expected in donor_files.items():
            path = WORKING / relative
            self.assertTrue(path.is_file(), relative)
            self.assertEqual(git_blob_sha(path), expected, relative)

    def test_pristine_snow_leopard_tree_stays_without_donor_files(self):
        for relative in self.manifest["donor_files"]:
            self.assertFalse((PRISTINE / relative).exists(), relative)

    def test_ppc_isa_implementation_is_live_in_libdtrace(self):
        isa = (WORKING / "libdtrace/dt_isadep_ppc.c").read_text()
        self.assertIn("#if defined(__ppc__) || defined(__ppc64__)", isa)
        for symbol in (
            "dt_pid_create_entry_probe",
            "dt_pid_create_return_probe",
            "dt_pid_create_offset_probe",
            "dt_pid_create_glob_offset_probes",
            "InvokeScanalyzer",
        ):
            self.assertIn(symbol, isa)

        self.assertIn(
            "18D79D9E0B2E60FC005BEE83 /* dt_isadep_ppc.c in Sources */",
            self.project,
        )
        self.assertIn(
            "18D79D770B2E5A07005BEE83 /* PBXTargetDependency */",
            self.project,
        )

        sources = re.search(
            r"^\\t\\t6EBC97EB099BFB9E0001019C\\b.*?^\\t\\t};$",
            self.project,
            re.M | re.S,
        )
        shell = re.search(
            r"^\\t\\tD2EFEB7D0A6E9E200021B5E2\\b.*?^\\t\\t};$",
            self.project,
            re.M | re.S,
        )
        self.assertIsNotNone(sources)
        self.assertIsNotNone(shell)
        self.assertIn("18D79D9E0B2E60FC005BEE83 /* dt_isadep_ppc.c in Sources */", sources.group(0))
        self.assertNotIn("18D79D9E0B2E60FC005BEE83", shell.group(0))

    def test_leopard_scanalyzer_pbx_objects_are_defined_once(self):
        object_ids = (
            "18D79D590B2E5916005BEE83",  # target
            "18D79D5A0B2E5916005BEE83",  # product
            "18D79D760B2E5A07005BEE83",  # proxy
            "18D79D770B2E5A07005BEE83",  # dependency
            "18D79D9C0B2E60FC005BEE83",  # PPC source ref
            "18D79D9E0B2E60FC005BEE83",  # PPC source build ref
            "18D79CDF0B2E44A4005BEE83",  # group
            "18D79D560B2E5916005BEE83",  # headers phase
            "18D79D570B2E5916005BEE83",  # sources phase
            "18D79D580B2E5916005BEE83",  # frameworks phase
            "18D79D5E0B2E5935005BEE83",  # config list
            "D2D272CB0A6C637D0097D37F",  # regs_ppc.d file ref
            "D2D272D30A6C63EC0097D37F",  # regs_ppc.d copy build ref
        )
        for oid in object_ids:
            definitions = re.findall(r"^\t\t" + oid + r"\b", self.project, re.M)
            self.assertEqual(len(definitions), 1, oid)


    def test_ppc_register_library_is_installed_with_libdtrace(self):
        copy_phase = re.search(
            r"^\\t\\t1892F88C0A111CD9004957F8\\b.*?^\\t\\t};$",
            self.project,
            re.M | re.S,
        )
        scripts_group = re.search(
            r"^\\t\\t6EBC9886099D41360001019C\\b.*?^\\t\\t};$",
            self.project,
            re.M | re.S,
        )
        self.assertIsNotNone(copy_phase)
        self.assertIsNotNone(scripts_group)
        self.assertIn(
            "D2D272D30A6C63EC0097D37F /* regs_ppc.d in CopyFiles */",
            copy_phase.group(0),
        )
        self.assertIn(
            "D2D272CB0A6C637D0097D37F /* regs_ppc.d */",
            scripts_group.group(0),
        )
        self.assertIn(
            'mv $DSTROOT/usr/lib/dtrace/regs.d $DSTROOT/usr/lib/dtrace/regs_x86_64.d',
            self.project,
        )

    def test_scanalyzer_target_preserves_apple_ppc_scope(self):
        self.assertIn('18D79D590B2E5916005BEE83 /* libscanalyzer.a */', self.project)
        for config_id in ("18D79D5F0B2E5935005BEE83", "18D79D600B2E5935005BEE83"):
            match = re.search(
                r"^\\t\\t" + config_id + r"\\b.*?^\\t\\t};$",
                self.project,
                re.M | re.S,
            )
            self.assertIsNotNone(match, config_id)
            block = match.group(0)
            self.assertIn("\t\t\t\tARCHS = ppc;", block)
            self.assertIn(
                '\t\t\t\tVALID_ARCHS = "ppc64 ppc7400 ppc970 ppc";',
                block,
            )
        self.assertGreaterEqual(self.project.count('"-lscanalyzer",'), 2)
        # The Snow core libdtrace target remains PPC32/i386/x86_64, not PPC64.
        self.assertIn('VALID_ARCHS = "x86_64 i386 ppc";', self.project)


if __name__ == "__main__":
    unittest.main()
