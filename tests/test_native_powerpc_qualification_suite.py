"""Source-only guard for the aggregate native PowerPC qualification suite."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "tools/native-ppc-qualification-suite.sh"
DOC = ROOT / "docs/NATIVE_POWERPC_CI.md"
WORKFLOW = ROOT / ".github/workflows/native-ppc-qualification-suite-source.yml"

PPC32_GATES = (
    "tools/native-ppc-darwin10-smoke.sh",
    "tools/native-applemacrisc2pe-pfparse-ppc-build.sh",
    "tools/native-applemacrisc2pe-ppc-build.sh",
    "tools/native-libauto-141.2-ppc-build.sh",
    "tools/native-appleusbaudio-273-ppc-build.sh",
    "tools/native-configd-293.8-ppc-build.sh",
    "tools/native-autofs-154-ppc-build.sh",
    "tools/native-apple16x50serial-24-ppc-build.sh",
    "tools/native-ioatafamily-251.0.1-downstream-ppc-build.sh",
    "tools/native-usbtracer-424.4.1-ppc-build.sh",
    "tools/native-appleraid-4.0.6-ppc-build.sh",
    "tools/native-applepmu-ppc-build.sh",
    "tools/native-ioadbfamily-6-pmu-adb-ppc-build.sh",
    "tools/native-iopccardfamily-48-pmu-eject-ppc-build.sh",
    "tools/native-aoa-missing-codecs-ppc-build.sh",
)
PPC64_GATE = "tools/native-libauto-141.2-ppc64-build.sh"


class NativePowerPCQualificationSuiteTests(unittest.TestCase):
    def test_all_prepared_native_gates_are_orchestrated(self):
        suite = SUITE.read_text(encoding="utf-8")
        for gate in PPC32_GATES + (PPC64_GATE,):
            self.assertTrue((ROOT / gate).is_file(), gate)
            self.assertIn(gate, suite)
        for gate in PPC32_GATES:
            self.assertEqual(suite.count(gate), 1, gate)

    def test_suite_preserves_native_and_non_loading_boundaries(self):
        suite = SUITE.read_text(encoding="utf-8")
        for token in (
            '[ "$(uname -s)" = Darwin ]',
            "10.*",
            "powerpc|powerpc64",
            "NATIVE_PPC_DARWIN10_QUALIFICATION_SUITE",
            "SLPPC_INCLUDE_PPC64",
            "summary.tsv",
            "result.txt",
            "candidate_promotion=not_performed",
            "hardware_mutation=not_performed",
        ):
            self.assertIn(token, suite)
        for forbidden in ("kextload ", "kextutil ", "kmutil "):
            self.assertNotIn(forbidden, suite)

    def test_suite_collects_every_gate_before_failing(self):
        suite = SUITE.read_text(encoding="utf-8")
        self.assertIn("failures=$((failures + 1))", suite)
        self.assertIn('if [ "$failures" -ne 0 ]; then', suite)
        last_ppc32 = suite.index(
            "run_gate aoa-missing-codecs tools/native-aoa-missing-codecs-ppc-build.sh"
        )
        final_failure = suite.index('if [ "$failures" -ne 0 ]; then')
        self.assertLess(last_ppc32, final_failure)

    def test_ppc64_is_explicit_or_capability_detected(self):
        suite = SUITE.read_text(encoding="utf-8")
        self.assertIn("hw.cpu64bit_capable", suite)
        self.assertIn("hw.optional.64bitops", suite)
        self.assertIn("host-not-confirmed-ppc64", suite)
        self.assertIn("SLPPC_INCLUDE_PPC64=1", suite)

    def test_documentation_and_ci_point_to_suite(self):
        doc = DOC.read_text(encoding="utf-8")
        workflow = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("tools/native-ppc-qualification-suite.sh", doc)
        self.assertIn("SLPPC_INCLUDE_PPC64", doc)
        for gate_name in (
            "autofs-154",
            "Apple16X50Serial-24",
            "IOATAFamily-251.0.1",
            "IOATAPIProtocolTransport-251.0.1",
            "USBTracer",
            "AppleRAID-4.0.6",
        ):
            self.assertIn(gate_name, doc)
        self.assertIn("tests.test_native_powerpc_qualification_suite", workflow)
        self.assertIn("tools/native-ppc-qualification-suite.sh", workflow)


if __name__ == "__main__":
    unittest.main()
