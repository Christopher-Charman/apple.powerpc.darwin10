"""Source-only contract for Leopard PPC onboard-audio donor sources."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "src/releases/10.5.8"
TREES = {
    "AppleI2S-101.3.1": "3cb032ae988ea423494ccb629b17bc710ead7fab",
    "AppleOnboardAudio-258.3.1": "88fd23eb2748bfbdd0899d62fc01358f627c56a7",
}


class LeopardPPCOnboardAudioDonorTests(unittest.TestCase):
    def test_exact_tree_identities(self):
        for name, expected in sorted(TREES.items()):
            actual = subprocess.check_output(
                ["git", "rev-parse", "HEAD:src/releases/10.5.8/" + name],
                cwd=str(ROOT), universal_newlines=True,
            ).strip()
            self.assertEqual(actual, expected, name)

    def test_apple_i2s_uses_keylargo_platform_functions(self):
        header = (BASE / "AppleI2S-101.3.1/AppleI2S.h").read_text(encoding="latin-1")
        source = (BASE / "AppleI2S-101.3.1/AppleI2S.cpp").read_text(encoding="latin-1")

        self.assertIn("class AppleI2S : public IOService", header)
        self.assertIn("callPlatformFunction", header)
        self.assertIn("key largo or K2", header)
        self.assertIn('publishResource("AppleI2S", this)', source)
        self.assertIn("keyLargoDrv->callPlatformFunction", source)

    def test_onboard_audio_uses_ioaudio_and_platform_services(self):
        root = BASE / "AppleOnboardAudio-258.3.1"
        project = (root / "AppleOnboardAudio.xcodeproj/project.pbxproj").read_text(
            encoding="latin-1"
        )
        header = (root / "AppleOnboardAudio/AppleOnboardAudio.h").read_text(
            encoding="latin-1"
        )
        i2c = (
            root / "AppleOnboardAudio/PlatformInterfaceI2C_PlatformFunction.cpp"
        ).read_text(encoding="latin-1")
        gpio = (
            root / "AppleOnboardAudio/PlatformInterfaceGPIO_PlatformFunction.cpp"
        ).read_text(encoding="latin-1")

        self.assertIn("class AppleOnboardAudio : public IOAudioDevice", header)
        self.assertIn("IOAudioFamily.kext/Contents/PlugIns", project)
        self.assertIn("com.apple.driver.IOI2CFamily", project)
        self.assertIn("com.apple.driver.IOPlatformFunction", project)
        self.assertIn('serviceMatching ( "AppleKeyLargo" )', i2c)
        self.assertIn('serviceMatching ( "AppleK2" )', i2c)
        self.assertIn("IOI2CClientRead", i2c)
        self.assertIn("IOI2CClientWrite", i2c)
        self.assertIn('serviceMatching ( "AppleKeyLargo" )', gpio)
        self.assertIn("kAppleGPIO_SetHeadphoneMute", gpio)

    def test_dbdma_and_i2s_transport_paths_are_present(self):
        root = BASE / "AppleOnboardAudio-258.3.1"
        project = (root / "AppleOnboardAudio.xcodeproj/project.pbxproj").read_text(
            encoding="latin-1"
        )

        self.assertIn("AppleDBDMAAudio.kext", project)
        self.assertIn("AudioI2SControl.kext", project)
        self.assertTrue(
            (root / "AppleOnboardAudio/PlatformInterfaceDBDMA_PlatformFunction_K2.cpp").is_file()
        )
        self.assertTrue(
            (root / "AppleOnboardAudio/PlatformInterfaceI2S_PlatformFunction.cpp").is_file()
        )


if __name__ == "__main__":
    unittest.main()
