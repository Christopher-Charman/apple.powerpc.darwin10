"""Regression guards for ApplePMU donor recovery and Snow client ABI mapping."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DONOR = ROOT / "historical/donors/ApplePMU-xnu-1.1"
EXPECTED_TREE = "19da2fa23ccb48aa0e00ecbf561e42eeda7fe1ef"

IOI2C = ROOT / "src/powerpc/IOI2CFamily-111.0.2"
APPLEI2C = ROOT / "src/powerpc/AppleI2C-400.0.3"
IOGRAPHICS = ROOT / "src/powerpc/IOGraphics-392.1"
MACRISC2 = ROOT / "src/powerpc/AppleMacRISC2PE-187.0.5"
MACRISC4 = ROOT / "src/powerpc/AppleMacRISC4PE-204.0.9"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
POWERMANAGEMENT = ROOT / "src/powerpc/PowerManagement-211.14"
IOADB = ROOT / "src/powerpc/IOADBFamily-6"
PCCARD = ROOT / "src/powerpc/IOPCCardFamily-48"
CLIENT_CONTRACT = ROOT / "docs/provenance/ApplePMU-snow-client-contract.md"


class ApplePMUHistoricalDonorTests(unittest.TestCase):
    def test_scoped_donor_tree_identity(self):
        tree = subprocess.check_output(
            ["git", "rev-parse", "HEAD:historical/donors/ApplePMU-xnu-1.1"],
            cwd=str(ROOT),
            universal_newlines=True,
        ).strip()
        self.assertEqual(tree, EXPECTED_TREE)

    def test_historical_apple_transport_and_platform_hooks_are_present(self):
        source = (DONOR / "pmu.cpp").read_text(encoding="latin-1")
        private = (DONOR / "pmupriv.h").read_text(encoding="latin-1")
        misc = (DONOR / "pmumisc.h").read_text(encoding="latin-1")

        self.assertIn("OSDefineMetaClassAndStructors(ApplePMU,IOService)", source)
        self.assertIn("ApplePMU::sendMiscCommand", source)
        self.assertIn("ApplePMU::registerForADBInterrupts", source)
        self.assertIn("PE_read_write_time_of_day = PMU_PE_read_write_time_of_day", source)
        self.assertIn("PE_halt_restart =PMU_PE_halt_restart", source)
        self.assertIn('publishResource( "IORTC", this )', source)
        self.assertIn("publishResource(kPMUname, this)", source)
        self.assertIn("class ApplePMU : IOService", private)

        for symbol in (
            "kPMUDoPCMCIAEject",
            "kPMUPmgrPWRoff",
            "kPMUsleepReq",
            "kPMUresetCPU",
            "kPMUreadExtSwitches",
        ):
            self.assertIn(symbol, misc)

    def test_historical_provider_predates_later_platform_function_abi(self):
        source = (DONOR / "pmu.cpp").read_text(encoding="latin-1")
        header = (DONOR / "pmupriv.h").read_text(encoding="latin-1")
        combined = source + header

        for later_symbol in (
            "registerForPMUInterrupts",
            "deRegisterClient",
            "setSpeedNow",
            "prepareForSleep",
            "recoverFromSleep",
            "callPlatformFunction",
        ):
            self.assertNotIn(later_symbol, combined)

    def test_manifest_pins_donor_and_later_interface_evidence(self):
        manifest = json.loads((DONOR / "SOURCE.json").read_text(encoding="utf-8"))
        self.assertEqual(
            manifest["source_identity"]["source_commit"],
            "1fa6ce3b7e7926a8dbb73ea754e891b346407f04",
        )
        evidence = manifest["interface_reconstruction_evidence"]
        self.assertEqual(
            evidence["commit"],
            "1803de6542e90ac878fd99aa808b15449a124fb4",
        )
        self.assertEqual(
            set(evidence["observed_contract"]),
            {
                "sendMiscCommand",
                "registerForPMUInterrupts",
                "deRegisterClient",
                "sleepNow",
                "callPlatformFunction",
            },
        )
        self.assertEqual(
            set(manifest["snow_client_contract"]["platform_functions"]),
            {
                "sendMiscCommand",
                "registerForPMUInterrupts",
                "deRegisterClient",
                "sleepNow",
                "setSpeedNow",
                "cpuReset",
                "prepareForSleep",
                "recoverFromSleep",
            },
        )
        self.assertEqual(
            manifest["snow_client_contract"]["resource_match"],
            "IOPMU",
        )

    def test_current_consumer_acceptance_is_external_to_immutable_donor(self):
        donor_manifest = json.loads((DONOR / "SOURCE.json").read_text(encoding="utf-8"))
        consumers = donor_manifest["snow_client_contract"]["consumers"]
        self.assertIn("platform target not yet accepted", consumers["AppleMacRISC2PE-187.0.5/MacRISC2CPU"])
        self.assertIn("preserved but unaccepted target", consumers["IOPCCardFamily-48/ApplePMUPCCardEject"])

        current = CLIENT_CONTRACT.read_text(encoding="utf-8")
        self.assertIn("MacRISC2CPU", current)
        self.assertIn("accepted source/build-policy", current)
        self.assertIn("ApplePMUPCCardEject", current)
        self.assertIn("accepted PPC32", current)
        self.assertIn("Immutable donor metadata boundary", current)

    def test_active_i2c_consumers_require_applepmu(self):
        pmu_controller = (
            IOI2C / "I2CControllers/IOI2CControllerPMU.cpp"
        ).read_text(encoding="latin-1")
        project = (
            IOI2C / "IOI2CFamily.xcodeproj/project.pbxproj"
        ).read_text(encoding="utf-8")
        ppci2c = (APPLEI2C / "PPCI2CInterface.cpp").read_text(encoding="latin-1")

        self.assertIn('serviceMatching("ApplePMU")', pmu_controller)
        self.assertIn('"sendMiscCommand"', pmu_controller)
        self.assertIn("IOI2CControllerPMU.cpp in Sources", project)
        self.assertIn("MODULE_NAME = com.apple.driver.IOI2CControllerPMU;", project)
        self.assertIn("PRODUCT_NAME = IOI2CControllerPMU;", project)
        self.assertIn("VALID_ARCHS = ppc;", project)

        self.assertIn('serviceMatching("ApplePMU")', ppci2c)
        self.assertIn('"sendMiscCommand"', ppci2c)
        self.assertIn('"registerForPMUInterrupts"', ppci2c)
        self.assertIn(
            "handlePMUi2cInterrupt(IOService *client, UInt8 interruptMask, "
            "UInt32 length, UInt8 *buffer)",
            ppci2c,
        )

    def test_graphics_and_platform_power_paths_require_later_abi(self):
        framebuffer = (
            IOGRAPHICS / "IOGraphicsFamily/IOFramebuffer.cpp"
        ).read_text(encoding="latin-1")
        risc4 = (MACRISC4 / "MacRISC4CPU.cpp").read_text(encoding="latin-1")
        u3 = (MACRISC4 / "U3.cpp").read_text(encoding="latin-1")
        root_domain = (
            XNU / "iokit/Kernel/IOPMrootDomain.cpp"
        ).read_text(encoding="latin-1")

        self.assertIn('serviceMatching("ApplePMU")', framebuffer)
        self.assertIn('"sendMiscCommand"', framebuffer)
        self.assertIn("#define readExtSwitches 0xDC", framebuffer)

        self.assertIn('resourceMatching("IOPMU")', risc4)
        self.assertIn('"sleepNow"', risc4)
        self.assertIn('"setSpeedNow"', risc4)
        self.assertIn('resourceMatching("IOPMU")', u3)

        self.assertIn('serviceMatching("ApplePMU")', root_domain)
        self.assertIn('"prepareForSleep"', root_domain)
        self.assertIn('"recoverFromSleep"', root_domain)

    def test_accepted_consumers_define_additional_provider_contract(self):
        risc2 = (MACRISC2 / "MacRISC2CPU.cpp").read_text(encoding="latin-1")
        pccard = (
            PCCARD / "pmueject/ApplePMUPCCardEject.cpp"
        ).read_text(encoding="latin-1")
        adb = (
            IOADB / "platform/drvApplePMU/IOPMUADBController.cpp"
        ).read_text(encoding="latin-1")

        for symbol in ('"sleepNow"', '"setSpeedNow"', '"cpuReset"'):
            self.assertIn(symbol, risc2)

        for source in (pccard, adb):
            self.assertIn('"sendMiscCommand"', source)
            self.assertIn('"registerForPMUInterrupts"', source)
            self.assertIn('"deRegisterClient"', source)

        manifest = json.loads(
            (ROOT / "patches/IOADBFamily-6-pmu-adb-ppc.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertTrue(manifest["restored_pmu_boundary"]["compiled"])
        self.assertTrue(manifest["restored_pmu_boundary"]["exported_header"])
        self.assertTrue(manifest["restored_pmu_boundary"]["personality_published"])
        self.assertFalse(manifest["apple_pmu_provider"]["active_source_promoted"])

    def test_powermanagement_listens_for_legacy_applepmu_messages(self):
        source = (
            POWERMANAGEMENT / "pmconfigd/pmconfigd.c"
        ).read_text(encoding="latin-1")
        self.assertIn('IOServiceNameMatching("ApplePMU")', source)
        self.assertIn("kIOPMUMessageLegacyAutoWake", source)
        self.assertIn("kIOPMUMessageLegacyAutoPower", source)
        self.assertIn("IOServiceAddInterestNotification", source)

    def test_no_active_snow_provider_is_promoted(self):
        self.assertFalse((ROOT / "src/powerpc/ApplePMU").exists())
        self.assertFalse((ROOT / "src/powerpc/ApplePMU-1.1").exists())


if __name__ == "__main__":
    unittest.main()
