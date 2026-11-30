"""Source-only contract for Leopard PPC thermal/power donor sources."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "src/releases/10.5.8"
TREES = {
    "DynamicPowerStep-1.6.0": "19caaba7efe55b28c0c9e0f06a411afb83659206",
    "AppleThermal-101.3.2": "0b6f780f2600ac0fc1048964bc049b27bb5eeb99",
    "AppleFan-110.3.1": "012bd9b905b0540b8f79552166cb8ec69ae37b59",
    "AppleGPIO-131.0.0": "4dbf8e63de70cde797f8af861491dfc80077ff47",
}


class LeopardPPCThermalPowerDonorTests(unittest.TestCase):
    def test_exact_tree_identities(self):
        for name, expected in sorted(TREES.items()):
            actual = subprocess.check_output(
                ["git", "rev-parse", "HEAD:src/releases/10.5.8/" + name],
                cwd=str(ROOT), universal_newlines=True,
            ).strip()
            self.assertEqual(actual, expected, name)

    def test_thermal_and_fan_consume_ppc_i2c(self):
        thermal_h = (BASE / "AppleThermal-101.3.2/AppleThermal.h").read_text(encoding="latin-1")
        thermal_cpp = (BASE / "AppleThermal-101.3.2/AppleThermal.cpp").read_text(encoding="latin-1")
        fan_h = (BASE / "AppleFan-110.3.1/AppleFan.h").read_text(encoding="latin-1")

        self.assertIn("PPCI2CInterface.h", thermal_h)
        self.assertIn("PPCI2CInterface.i2c-uni-n", thermal_cpp)
        self.assertIn("PPCI2CInterface.h", fan_h)

    def test_gpio_exposes_i2c_platform_path(self):
        gpio_project = (BASE / "AppleGPIO-131.0.0/AppleGPIO.pbproj/project.pbxproj").read_text()
        i2c_gpio = (BASE / "AppleGPIO-131.0.0/I2CGPIO.cpp").read_text()

        self.assertIn("IOI2CService", gpio_project)
        self.assertIn("I2CGPIODevice", gpio_project)
        self.assertIn("PPCI2CInterface.", i2c_gpio)
        self.assertIn("InstantiatePlatformFunctions", (BASE / "AppleGPIO-131.0.0/AppleGPIO.cpp").read_text())

    def test_dynamic_power_step_is_ppc_specific(self):
        source = (BASE / "DynamicPowerStep-1.6.0/DynamicPowerStep.c").read_text()
        self.assertIn("Return immediately if not on PowerPC.", source)
        self.assertIn("kIOPMDynamicPowerStepKey", source)
        self.assertIn("IOPMSetAggressiveness", source)


if __name__ == "__main__":
    unittest.main()
