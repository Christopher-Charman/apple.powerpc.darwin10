"""Target-specific guard for promoted AppleGPIO PowerPC source."""

import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/AppleGPIO-131.0.0"
DONOR_PATH = "src/releases/10.5.8/AppleGPIO-131.0.0"
ACTIVE = ROOT / ACTIVE_PATH
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
IOPF = (
    ROOT
    / "src/powerpc/AppleMacRISC2PE-187.0.5"
    / "IOPlatformFunction"
)
I2C = ROOT / "src/powerpc/AppleI2C-400.0.3"
IOI2C = ROOT / "src/powerpc/IOI2CFamily-111.0.2"
KEYLARGO = ROOT / "src/powerpc/AppleKeyLargo-172.3.1"
MANIFEST = ROOT / "patches/AppleGPIO-131.0.0-core-ppc.json"

ACTIVE_TREE = "b2eb2427d3ba01dcef0c34565b1b689eaa143c68"
DONOR_TREE = "4dbf8e63de70cde797f8af861491dfc80077ff47"
PROJECT = "AppleGPIO.pbproj/project.pbxproj"

ACCEPTED = (
    "com.apple.driver.AppleGPIO",
    "com.apple.driver.MacIOGPIO",
    "com.apple.driver.I2CGPIO",
    "com.apple.driver.IOI2CDriveBayGPIO",
)


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


def tree_blobs(path):
    output = subprocess.check_output(
        ["git", "ls-tree", "-r", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    )
    result = {}
    for line in output.splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[name] = (mode, sha)
    return result


def target_block(project, module):
    blocks = re.findall(
        r"buildSettings = \{(.*?)\n\t\t\t\};",
        project,
        flags=re.S,
    )
    matches = [b for b in blocks if "MODULE_NAME = {};".format(module) in b]
    if len(matches) != 1:
        raise AssertionError("target block {} count {}".format(module, len(matches)))
    return matches[0]


class AppleGPIOPromotionTests(unittest.TestCase):
    def test_active_and_donor_tree_identities(self):
        self.assertEqual(git_object(ACTIVE_PATH), ACTIVE_TREE)
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)

    def test_only_project_metadata_differs(self):
        active = tree_blobs(ACTIVE_PATH)
        donor = tree_blobs(DONOR_PATH)
        self.assertEqual(set(active), set(donor))
        changed = {name for name in active if active[name] != donor[name]}
        self.assertEqual(changed, {PROJECT})
        for name in active:
            if name.endswith((".cpp", ".h", ".c", ".s", ".S")):
                self.assertEqual(active[name], donor[name], name)

    def test_only_dependency_closed_targets_are_newly_ppc_valid(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")

        for module in ACCEPTED:
            block = target_block(project, module)
            self.assertIn("VALID_ARCHS = ppc;", block)
            self.assertIn('OTHER_CFLAGS = "-D_BIG_ENDIAN";', block)


    def test_active_ioplatformfunction_covers_applegpio_usage(self):
        header = (IOPF / "IOPlatformFunction.h").read_text(
            encoding="latin-1"
        )
        driver = (IOPF / "IOPlatformFunctionDriver.cpp").read_text(
            encoding="latin-1"
        )
        gpio = (ACTIVE / "AppleGPIO.cpp").read_text(encoding="latin-1")

        for symbol in (
            "getCommandFlags",
            "getCommandPHandle",
            "getCommandIterator",
            "getNextCommand",
        ):
            self.assertIn(symbol, header)
            self.assertIn(symbol, gpio)

        self.assertIn("InstantiatePlatformFunctions", driver)
        self.assertIn("InstantiatePlatformFunctions", gpio)

    def test_active_keylargo_covers_maciogpio_functions(self):
        macio = (ACTIVE / "MacIOGPIO.cpp").read_text(encoding="latin-1")
        macio_header = (ACTIVE / "MacIOGPIO.h").read_text(encoding="latin-1")
        keylargo = (KEYLARGO / "AppleKeyLargo.cpp").read_text(
            encoding="latin-1"
        )

        for macro, symbol in (
            ("kKeyLargoSafeWriteRegUInt8", "keyLargo_safeWriteRegUInt8"),
            ("kKeyLargoSafeReadRegUInt8", "keyLargo_safeReadRegUInt8"),
        ):
            self.assertIn(macro, macio)
            self.assertIn(macro, macio_header)
            self.assertIn(symbol, macio_header)
            self.assertIn(symbol, keylargo)

        self.assertIn("mac-io-publishChild", macio)
        self.assertIn("mac-io-publishChild", keylargo)

    def test_active_i2c_covers_i2cgpio_platform_calls(self):
        gpio = (ACTIVE / "I2CGPIO.cpp").read_text(encoding="latin-1")
        gpio_header = (ACTIVE / "I2CGPIO.h").read_text(encoding="latin-1")
        interface = (I2C / "PPCI2CInterface.cpp").read_text(
            encoding="latin-1"
        )

        for macro, symbol in (
            ("kOpenI2CBus", "openI2CBus"),
            ("kCloseI2CBus", "closeI2CBus"),
            ("kReadI2CBus", "readI2CBus"),
            ("kWriteI2CBus", "writeI2CBus"),
            ("kSetStandardSubMode", "setStandardSubMode"),
            ("kSetCombinedMode", "setCombinedMode"),
        ):
            self.assertIn(macro, gpio)
            self.assertIn(macro, gpio_header)
            self.assertIn(symbol, gpio_header)
            self.assertIn(symbol, interface)

    def test_active_ioi2c_service_sources_exist(self):
        self.assertTrue(
            (IOI2C / "I2CFamily/IOI2CService.h").is_file()
        )
        self.assertTrue(
            (IOI2C / "I2CFamily/IOI2CDevice.h").is_file()
        )

    def test_drivebay_uses_platform_function_interrupt_path(self):
        mgpio = (ACTIVE / "IOI2CDriveBayMGPIO.cpp").read_text(
            encoding="latin-1"
        )
        self.assertIn('"platform-drivebay-sense"', mgpio)
        self.assertIn("resourceMatching(fDrivebaySenseSym)", mgpio)
        self.assertIn("kIOPFInterruptRegister", mgpio)

        pmu = mgpio.index('serviceMatching("ApplePMU")')
        comment_start = mgpio.rfind("/*", 0, pmu)
        comment_end = mgpio.find("*/", pmu)
        self.assertGreaterEqual(comment_start, 0)
        self.assertGreater(comment_end, pmu)
        active = mgpio[:comment_start] + mgpio[comment_end + 2:]
        self.assertNotIn('serviceMatching("ApplePMU")', active)
        self.assertNotIn('"registerForPMUInterrupts"', active)

    def test_drivebay_platform_function_provider_is_active(self):
        gpio = (ACTIVE / "AppleGPIO.cpp").read_text(encoding="latin-1")
        platform = (IOPF / "IOPlatformFunction.cpp").read_text(
            encoding="latin-1"
        )
        self.assertIn("func->publishPlatformFunction(this)", gpio)
        self.assertIn("publishPlatformFunction", platform)
        self.assertIn(
            "handler->publishResource(platformFunctionSymbol, handler)",
            platform,
        )

    def test_drivebay_ioi2c_api_is_present(self):
        header = (IOI2C / "I2CFamily/IOI2CDevice.h").read_text(
            encoding="latin-1"
        )
        source = (IOI2C / "I2CFamily/IOI2CDevice.cpp").read_text(
            encoding="latin-1"
        )
        for symbol in (
            "readI2C",
            "writeI2C",
            "lockI2CBus",
            "unlockI2CBus",
            "freeI2CResources",
        ):
            self.assertIn(symbol, header)
            self.assertIn(symbol, source)

    def test_snow_generic_service_and_pm_surfaces_exist(self):
        service = (XNU / "iokit/IOKit/IOService.h").read_text(
            encoding="latin-1"
        )
        for symbol in (
            "callPlatformFunction",
            "publishResource",
            "waitForService",
            "resourceMatching",
            "PMinit",
            "joinPMtree",
            "registerPowerDriver",
            "powerStateWillChangeTo",
            "powerStateDidChangeTo",
        ):
            self.assertIn(symbol, service)

    def test_manifest_accepts_dependency_closed_targets(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], ACTIVE_TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], DONOR_TREE)
        self.assertEqual(manifest["mutation"], "target-build-settings-only")
        self.assertEqual(set(manifest["accepted_targets"]), set(ACCEPTED))
        self.assertEqual(manifest["unaccepted_targets"], {})


if __name__ == "__main__":
    unittest.main()
