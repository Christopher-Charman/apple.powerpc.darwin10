"""Source/dependency guard for IOATAPIProtocolTransport-251.0.1."""
import json
import pathlib
import plistlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMP = ROOT / "src/powerpc/IOATAPIProtocolTransport-251.0.1"
INFO = COMP / "Info-IOATAPIProtocolTransport.plist"
PROJECT = COMP / "IOATAPIProtocolTransport.xcodeproj/project.pbxproj"
LOGGER = COMP / "ATAPILogger"
LOGGER_PROJECT = LOGGER / "ATAPILogger.xcodeproj/project.pbxproj"
MANIFEST = ROOT / "patches/IOATAPIProtocolTransport-251.0.1-source-dependency-boundary.json"
GATE = ROOT / "tools/native-ioatapi-251.0.1-ppc-build.sh"
SUITE = ROOT / "tools/native-ppc-qualification-suite.sh"

class IOATAPIDependencyBoundaryTests(unittest.TestCase):
    def test_transport_declares_expected_provider_contract(self):
        info = plistlib.loads(INFO.read_bytes())
        libs = info["OSBundleLibraries"]
        self.assertEqual(info["CFBundleVersion"], "2.5.1")
        self.assertEqual(info["IOKitPersonalities"]["IOATAPIProtocolTransport"]["IOProviderClass"], "IOATADevice")
        self.assertEqual(libs["com.apple.iokit.IOATAFamily"], "1.4.8f1")
        self.assertEqual(libs["com.apple.iokit.IOSCSIArchitectureModelFamily"], "1.0.0")
        for kpi in ("com.apple.kpi.iokit", "com.apple.kpi.libkern", "com.apple.kpi.mach", "com.apple.kpi.bsd"):
            self.assertEqual(libs[kpi], "9.0.0")

    def test_open_source_providers_are_represented(self):
        for path in (
            ROOT / "src/powerpc/IOATAFamily-251.0.1",
            ROOT / "src/powerpc/xnu-1504.15.3",
            ROOT / "src/powerpc/libutil-21",
        ):
            self.assertTrue(path.is_dir(), path)
        xnu_kdebug = (ROOT / "src/powerpc/xnu-1504.15.3/bsd/sys/kdebug.h").read_text(encoding="latin-1")
        self.assertIn("KERNEL_PRIVATE", xnu_kdebug)
        libutil_h = (ROOT / "src/powerpc/libutil-21/libutil.h").read_text(encoding="latin-1")
        libutil_exports = (ROOT / "src/powerpc/libutil-21/libutil.exports").read_text(encoding="latin-1")
        self.assertIn("reexec_to_match_kernel", libutil_h)
        self.assertIn("_reexec_to_match_kernel", libutil_exports)

    def test_ioscsi_is_explicit_private_sdk_runtime_boundary(self):
        release = (ROOT / "source-releases/10.6.8.json").read_text(encoding="utf-8")
        logger_project = LOGGER_PROJECT.read_text(encoding="utf-8")
        logger_source = (LOGGER / "ATAPILogger.cpp").read_text(encoding="latin-1")
        self.assertNotIn('"project": "IOSCSIArchitectureModelFamily"', release)
        self.assertIn("/System/Library/Frameworks/System.framework/PrivateHeaders", logger_project)
        self.assertIn("/System/Library/Frameworks/Kernel.framework/PrivateHeaders", logger_project)
        self.assertIn("#include <IOKit/scsi/IOSCSIArchitectureModelFamilyTimestamps.h>", logger_source)
        self.assertIn("#include <IOKit/scsi/IOSCSIArchitectureModelFamilyDebugging.h>", logger_source)

    def test_logger_links_libutil_and_parent_builds_logger(self):
        logger_project = LOGGER_PROJECT.read_text(encoding="utf-8")
        parent = PROJECT.read_text(encoding="utf-8")
        self.assertIn("/usr/lib/libutil.dylib", logger_project)
        self.assertIn("name = ATAPILogger;", parent)
        self.assertIn("remoteInfo = ATAPILogger;", parent)
        self.assertRegex(parent, r"(?s)/\* IOATAPIProtocolTransport \*/ = \{.*?dependencies = \(.*?PBXTargetDependency.*?\);")

    def test_component_private_headers_are_local_source(self):
        for path in (
            COMP / "IOATAPIProtocolTransportTimeStamps.h",
            COMP / "IOATAPIProtocolTransportDebugging.h",
        ):
            self.assertTrue(path.is_file(), path)

    def test_manifest_and_native_gate_boundary(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertFalse(data["source_mutation"])
        self.assertFalse(data["release_inventory"]["ioscsi_oss_project"])
        self.assertIn("closed Snow SDK/runtime", data["transport"]["os_bundle_libraries"]["com.apple.iokit.IOSCSIArchitectureModelFamily"]["classification"])
        gate = GATE.read_text(encoding="utf-8")
        self.assertIn('target="IOATAPIProtocolTransport"', gate)
        self.assertIn("logger_execution=not_performed", gate)
        self.assertIn("storage_io=not_performed", gate)
        suite = SUITE.read_text(encoding="utf-8")
        self.assertIn("run_gate ioatafamily-downstream tools/native-ioatafamily-251.0.1-downstream-ppc-build.sh", suite)
        chained = (ROOT / "tools/native-ioatafamily-251.0.1-downstream-ppc-build.sh").read_text(encoding="utf-8")
        self.assertIn("native-ioatapi-251.0.1-ppc-build.sh", chained)

if __name__ == "__main__":
    unittest.main()
