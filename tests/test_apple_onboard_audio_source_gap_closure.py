"""Regression guard for AppleOnboardAudio-258.3.1 published-source gap closure."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AOA = ROOT / "src/powerpc/AppleOnboardAudio-258.3.1/AppleOnboardAudio"
MANIFEST = ROOT / "patches/AppleOnboardAudio-258.3.1-source-gap-closure.json"
PATCH = ROOT / "patches/AppleOnboardAudio-258.3.1-source-gap-closure.patch"


class AppleOnboardAudioSourceGapClosureTests(unittest.TestCase):
    def test_codec_enum_supplies_pcm3052_and_count_without_renumbering_existing_values(self):
        header = (AOA / "AppleOnboardAudioUserClient.h").read_text(encoding="latin-1")
        sequence = (
            "kCodec_Unknown = 0,\n"
            "\tkCodec_TAS3004,\n"
            "\tkCodec_CS8406,\n"
            "\tkCodec_CS8420,\n"
            "\tkCodec_CS8416,\n"
            "\tkCodec_PCM3052,\n"
            "\tkCodec_NumberOfTypes"
        )
        self.assertIn(sequence, header)
        i2c_h = (AOA / "PlatformInterfaceI2C.h").read_text(encoding="latin-1")
        i2c_cpp = (AOA / "PlatformInterfaceI2C.cpp").read_text(encoding="latin-1")
        pf_h = (AOA / "PlatformInterfaceI2C_PlatformFunction.h").read_text(encoding="latin-1")
        self.assertIn("mMAPArray[kCodec_NumberOfTypes]", i2c_h)
        self.assertIn("kCodec_NumberOfTypes <= codecRef", i2c_cpp)
        self.assertIn("mCodecIOServiceArray[kCodec_NumberOfTypes]", pf_h)

    def test_cpu_usage_helper_is_declared_called_and_defined(self):
        decl = (AOA / "AppleDBDMAFloatLib.h").read_text(encoding="latin-1")
        caller = (AOA / "AppleDBDMAAudio.cpp").read_text(encoding="latin-1")
        impl = (AOA / "AppleDBDMAClip.c").read_text(encoding="latin-1")
        self.assertIn("convertNanosToPercent (UInt64 inNumerator, UInt64 inDenominator, float * percent)", decl)
        self.assertGreaterEqual(caller.count("convertNanosToPercent("), 2)
        self.assertIn("static double UInt64ToDouble (UInt64 inValue)", impl)
        self.assertIn("void convertNanosToPercent (UInt64 inNumerator, UInt64 inDenominator, float * percent)", impl)
        self.assertIn("inDenominator ?", impl)
        self.assertIn("4294967296.0", impl)

    def test_provenance_is_pinned_and_scope_remains_source_only(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["base_powerpc_commit"], "c48410613f934f8ec2b8978d1c5012613afd12ad")
        donor = manifest["donor_evidence"]
        self.assertEqual(donor["repository"], "nyg/PowerDarwin")
        self.assertEqual(donor["commit"], "3b611607d1e5c73b8edfa289408c987d635691af")
        self.assertEqual(donor["deviations"], ["D90", "D93"])
        self.assertIn("No compilation", manifest["validation_boundary"])
        patch = PATCH.read_text(encoding="utf-8")
        for token in ("kCodec_PCM3052", "kCodec_NumberOfTypes", "convertNanosToPercent"):
            self.assertIn(token, patch)
        subprocess.check_call(
            [
                "git",
                "apply",
                "--check",
                "--directory=src/releases/10.5.8/AppleOnboardAudio-258.3.1",
                str(PATCH),
            ],
            cwd=str(ROOT),
        )


if __name__ == "__main__":
    unittest.main()
