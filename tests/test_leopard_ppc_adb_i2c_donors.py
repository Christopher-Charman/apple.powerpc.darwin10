"""Source-only contract for the Leopard PPC ADB/I2C donor layer."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "src/releases/10.5.8"
TREES = {
    "IOI2CFamily-111.0.2": "fd6506dace2f0886ec3e83d994fc3e44bba7e3c8",
    "AppleI2C-400.0.3": "1ec00cff53444fce1999e382be93bfa66eddf607",
    "IOADBFamily-6": "2a1a5e26636168143bdff3a3def412f004ffea1c",
    "AppleADBKeyboard-239.1": "851143a7adf05b08081bf155eb77beb4ef3e84cd",
    "AppleADBMouse-212": "1c1bd6d9dcc0161540bd165f2340b98c67075188",
    "AppleADBButtons-300": "ddc1d80742f119469e93fb230ef19044e520ed08",
}


class LeopardPPCADBI2CDonorTests(unittest.TestCase):
    def test_exact_tree_identities(self):
        for name, expected in sorted(TREES.items()):
            actual = subprocess.check_output(
                ["git", "rev-parse", "HEAD:src/releases/10.5.8/" + name],
                cwd=str(ROOT), universal_newlines=True,
            ).strip()
            self.assertEqual(actual, expected, name)

    def test_ioi2c_matches_existing_snow_leopard_gitlink(self):
        gitlink = subprocess.check_output(
            ["git", "rev-parse", "HEAD:src/apple-darwin-10.6.8/IOI2CFamily"],
            cwd=str(ROOT), universal_newlines=True,
        ).strip()
        self.assertEqual(gitlink, "7e0cc3f7e809668d5ec44d360b6e8974348b7537")

    def test_adb_drivers_consume_ioadb_family(self):
        keyboard_h = (BASE / "AppleADBKeyboard-239.1/AppleADBKeyboard.h").read_text()
        mouse_h = (BASE / "AppleADBMouse-212/AppleADBMouse.h").read_text()
        buttons_h = (BASE / "AppleADBButtons-300/AppleADBButtons.h").read_text()
        keyboard_project = (
            BASE / "AppleADBKeyboard-239.1/AppleADBKeyboard.pbproj/project.pbxproj"
        ).read_text()

        for header in (keyboard_h, mouse_h, buttons_h):
            self.assertIn("IOKit/adb/IOADBDevice.h", header)
        self.assertIn("com.apple.iokit.IOADBFamily", keyboard_project)
        self.assertIn("IOADBDevice", keyboard_project)

    def test_apple_i2c_exposes_ppc_i2c_interface(self):
        interface = (BASE / "AppleI2C-400.0.3/PPCI2CInterface.h").read_text()
        project = (BASE / "AppleI2C-400.0.3/AppleI2C.pbproj/project.pbxproj").read_text()

        self.assertIn("class PPCI2CInterface", interface)
        self.assertIn("keylargo I2C interface", interface)
        self.assertIn("PPCI2CInterface", project)
        self.assertIn("I2CUserClient", project)


if __name__ == "__main__":
    unittest.main()
