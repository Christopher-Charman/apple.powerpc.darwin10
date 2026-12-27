"""Guard the native Darwin 10 PowerPC ApplePMU build harness."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/native-applepmu-ppc-build.sh"


class NativeApplePMUPpcBuildHarnessTests(unittest.TestCase):
    def test_harness_is_posix_shell_syntax_valid(self):
        result = subprocess.run(
            ["sh", "-n", str(SCRIPT)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_harness_requires_native_darwin10_powerpc(self):
        script = SCRIPT.read_text(encoding="utf-8")
        self.assertIn('[ "$(uname -s)" = Darwin ]', script)
        self.assertIn('10.*)', script)
        self.assertIn('case "$(uname -p)" in', script)
        self.assertIn("powerpc|powerpc64)", script)
        self.assertIn("PowerPC host required", script)

    def test_harness_builds_only_the_isolated_candidate(self):
        script = SCRIPT.read_text(encoding="utf-8")
        self.assertIn(
            "historical/reconstructions/ApplePMU-snow-adapter/ApplePMU.xcodeproj",
            script,
        )
        self.assertIn("-target ApplePMU", script)
        self.assertIn("-configuration Development", script)
        self.assertIn("ARCHS=ppc", script)
        self.assertIn("VALID_ARCHS=ppc", script)
        self.assertIn("MACOSX_DEPLOYMENT_TARGET=10.6", script)

        self.assertIn('build > "$run_dir/xcodebuild.log" 2>&1', script)
        self.assertIn("build_status=$?", script)
        self.assertIn('if [ "$build_status" -ne 0 ]; then', script)
        self.assertIn('exit "$build_status"', script)
        self.assertNotIn('build 2>&1 | tee "$run_dir/xcodebuild.log"', script)

    def test_harness_qualifies_macho_without_loading_kext(self):
        script = SCRIPT.read_text(encoding="utf-8")
        for tool in ("file", "lipo", "otool", "nm", "shasum"):
            self.assertIn(tool, script)
        self.assertIn("expected a thin ppc ApplePMU KEXT executable", script)
        self.assertIn("load_test=not_performed", script)
        self.assertIn("hardware_runtime=not_performed", script)
        self.assertNotIn("kextload", script)
        self.assertNotIn("kextutil", script)

    def test_harness_preserves_build_evidence(self):
        script = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("environment.txt", script)
        self.assertIn("xcodebuild.log", script)
        self.assertIn("undefined-symbols.txt", script)
        self.assertIn("result.txt", script)
        self.assertIn("evidence_dir=$run_dir", script)


    def test_candidate_project_wires_only_later_provider_sources(self):
        project = (
            ROOT
            / "historical/reconstructions/ApplePMU-snow-adapter/ApplePMU.xcodeproj"
            / "project.pbxproj"
        ).read_text(encoding="utf-8")
        expected_sources = (
            "pmu.cpp",
            "ApplePMUUserClient.cpp",
            "IOPMURTCController.cpp",
            "IOPMUPwrController.cpp",
            "IOPMUPowerSource.cpp",
        )
        for source in expected_sources:
            self.assertIn("/* {} in Sources */".format(source), project)
        self.assertNotIn("IOPMUADBController.cpp in Sources", project)
        self.assertNotIn("IOPMUNVRAMController.cpp in Sources", project)
        self.assertEqual(project.count("ARCHS = ppc;"), 6)
        self.assertEqual(project.count("VALID_ARCHS = ppc;"), 3)
        self.assertIn("MODULE_NAME = com.apple.driver.ApplePMU;", project)
        self.assertIn("com.apple.kernel.6.0", project)
        self.assertIn("com.apple.kpi.private", project)

    def test_candidate_personality_matches_provider_boundary(self):
        plist = (
            ROOT
            / "historical/reconstructions/ApplePMU-snow-adapter/Info-ApplePMU.plist"
        ).read_text(encoding="utf-8")
        for value in (
            "<string>ApplePMU</string>",
            "<string>com.apple.driver.ApplePMU</string>",
            "<string>pmu</string>",
            "<string>AppleVIADevice</string>",
            "<string>KEXT</string>",
        ):
            self.assertIn(value, plist)


if __name__ == "__main__":
    unittest.main()
