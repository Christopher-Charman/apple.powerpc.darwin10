"""Source/dependency guard for Apple16X50Serial-24 PowerPC core target."""
import json
import pathlib
import plistlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
DRIVER = ROOT / "src/powerpc/Apple16X50Serial-24"
PROJECT = DRIVER / "Apple16X50Serial.xcodeproj/project.pbxproj"
DRIVER_INFO = DRIVER / "Info-Apple16X50Serial.plist"
PCI = ROOT / "src/powerpc/IOPCIFamily-144"
SERIAL = ROOT / "src/powerpc/IOSerialFamily-56"
MANIFEST = ROOT / "patches/Apple16X50Serial-24-source-dependency-boundary.json"
GATE = ROOT / "tools/native-apple16x50serial-24-ppc-build.sh"
SUITE = ROOT / "tools/native-ppc-qualification-suite.sh"

def object_text(project, object_id):
    match = re.search(rf"(?ms)^\t\t{object_id} /\* .*?^\t\t\}};", project)
    if not match:
        raise AssertionError(f"missing Xcode project object {object_id}")
    return match.group()

class Apple16X50SerialDependencyBoundaryTests(unittest.TestCase):
    def test_core_target_is_independent_and_ppc(self):
        project = PROJECT.read_text(encoding="utf-8")
        core = object_text(project, "C1D77DA70DD4BCB4001E21DB")
        self.assertIn("name = Apple16X50Serial;", core)
        self.assertRegex(core, r"dependencies = \(\s*\);")
        for cfg in (
            "C1D77DC10DD4BCB4001E21DB",
            "C1D77DC20DD4BCB4001E21DB",
            "C1D77DC30DD4BCB4001E21DB",
            "C1D77DC40DD4BCB4001E21DB",
            "C1D77DC50DD4BCB4001E21DB",
        ):
            self.assertIn("ARCHS = ppc;", object_text(project, cfg))
        self.assertIn("name = Apple16X50ACPI;", project)

    def test_declared_bundle_floors_are_satisfied(self):
        driver = plistlib.loads(DRIVER_INFO.read_bytes())
        libs = driver["OSBundleLibraries"]
        self.assertEqual(driver["IOKitPersonalities"]["PCI 16X50 Serial Port"]["IOProviderClass"], "IOPCIDevice")
        self.assertEqual(libs["com.apple.iokit.IOPCIFamily"], "2.5")
        self.assertEqual(libs["com.apple.iokit.IOSerialFamily"], "10.0.2")

        pci = plistlib.loads((PCI / "Info-IOPCIFamily.plist").read_bytes())
        serial = plistlib.loads((SERIAL / "IOSerialFamily.kmodproj/IOSerialFamily-Info.plist").read_bytes())
        self.assertEqual(pci["CFBundleVersion"], "2.6.5")
        self.assertEqual(serial["CFBundleVersion"], "10.0.3")

    def test_consumed_iopci_contract_is_present(self):
        header = (PCI / "IOKit/pci/IOPCIDevice.h").read_text(encoding="latin-1")
        source = (DRIVER / "Apple16X50PCI.cpp").read_text(encoding="latin-1")
        self.assertIn("IOPCIDevice", source)
        for token in (
            "getDeviceNumber", "getFunctionNumber", "getBusNumber",
            "configRead32", "configWrite32", "mapDeviceMemoryWithRegister",
            "ioRead8", "ioWrite8", "setIOEnable", "setMemoryEnable",
            "setBusMasterEnable",
        ):
            self.assertIn(token, header, token)

    def test_consumed_ioserial_contract_is_present(self):
        uart = (DRIVER / "Apple16X50UARTSync.h").read_text(encoding="latin-1")
        rs232 = (SERIAL / "IOSerialFamily.kmodproj/IORS232SerialStreamSync.h").read_text(encoding="latin-1")
        stream = (SERIAL / "IOSerialFamily.kmodproj/IOSerialStreamSync.h").read_text(encoding="latin-1")
        project = (SERIAL / "IOSerialFamily.xcodeproj/project.pbxproj").read_text(encoding="utf-8")
        self.assertIn("public IORS232SerialStreamSync", uart)
        self.assertIn("class IORS232SerialStreamSync : public IOSerialStreamSync", rs232)
        for token in (
            "acquirePort", "releasePort", "setState", "getState", "watchState",
            "nextEvent", "executeEvent", "requestEvent", "enqueueEvent",
            "dequeueEvent", "enqueueData", "dequeueData",
        ):
            self.assertIn(token, stream, token)
        self.assertIn('ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc";', project)

    def test_darwinbuild_project_boundary_is_preserved(self):
        plist = (ROOT / "tooling/darwinbuild/plists/10A432.plist").read_text(encoding="utf-8")
        start = plist.index("\t\tApple16X50Serial = {")
        end = plist.index("\n\t\tAppleAPIC = {", start)
        block = plist[start:end]
        self.assertIn("version = 24;", block)
        for dep in ("IOACPIFamily,", "IOPCIFamily,", "IOSerialFamily,", "xnu,"):
            self.assertIn(dep, block)

    def test_manifest_and_native_gate_boundary(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertFalse(data["source_mutation"])
        self.assertEqual(data["target"], "Apple16X50Serial")
        self.assertEqual(data["bundle_dependencies"]["com.apple.iokit.IOPCIFamily"]["provider_version"], "2.6.5")
        self.assertEqual(data["bundle_dependencies"]["com.apple.iokit.IOSerialFamily"]["provider_version"], "10.0.3")
        gate = GATE.read_text(encoding="utf-8")
        self.assertIn('target="Apple16X50Serial"', gate)
        self.assertIn('ARCHS=ppc', gate)
        self.assertIn("kext_load=not_performed", gate)
        self.assertIn("pci_serial_runtime=not_performed", gate)
        self.assertIn("run_gate apple16x50serial", SUITE.read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
