"""Source/dependency guard for standalone IOUSBFamily USBTracer."""
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
USB = ROOT / "src/powerpc/IOUSBFamily-424.4.1"
TRACER = USB / "USBProberV2/USBTracer"
PROJECT = TRACER / "USBTracer.xcodeproj/project.pbxproj"
MANIFEST = ROOT / "patches/USBTracer-standalone-source-dependency-boundary.json"
GATE = ROOT / "tools/native-usbtracer-424.4.1-ppc-build.sh"
SUITE = ROOT / "tools/native-ppc-qualification-suite.sh"

class USBTracerDependencyBoundaryTests(unittest.TestCase):
    def test_standalone_project_is_ppc_and_has_bounded_links(self):
        project = PROJECT.read_text(encoding="utf-8")
        self.assertGreaterEqual(project.count("ARCHS = ppc;"), 2)
        self.assertGreaterEqual(project.count('VALID_ARCHS = "ppc i386 x86_64";'), 2)
        self.assertIn("/System/Library/Frameworks/IOKit.framework", project)
        self.assertIn("/usr/lib/libutil.dylib", project)
        frameworks = set(re.findall(r"/\\* ([^*]+(?:\\.framework|\\.dylib)) in Frameworks \\*/", project))
        self.assertEqual(frameworks, {"IOKit.framework", "libutil.dylib"})
        self.assertRegex(project, r"dependencies = \\(\\s*\\);")

    def test_reexec_helper_is_represented_by_libutil(self):
        source = (TRACER / "USBTracer.cpp").read_text(encoding="latin-1")
        header = (ROOT / "src/powerpc/libutil-21/libutil.h").read_text(encoding="latin-1")
        exports = (ROOT / "src/powerpc/libutil-21/libutil.exports").read_text(encoding="latin-1")
        self.assertIn("reexec_to_match_kernel()", source)
        self.assertIn("int reexec_to_match_kernel(void);", header)
        self.assertIn("_reexec_to_match_kernel", exports)

    def test_consumed_usb_and_kernel_headers_are_represented(self):
        tracer_header = (TRACER / "USBTracer.h").read_text(encoding="latin-1")
        providers = {
            "<IOKit/pwr_mgt/IOPM.h>": ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/pwr_mgt/IOPM.h",
            "<IOKit/usb/USB.h>": USB / "IOUSBFamily/Headers/USB.h",
            "<IOKit/usb/USBTracepoints.h>": USB / "IOUSBFamily/Headers/USBTracepoints.h",
            "<sys/kdebug.h>": ROOT / "src/powerpc/xnu-1504.15.3/bsd/sys/kdebug.h",
            '"IOUSBFamilyInfoPlist.pch"': USB / "IOUSBFamilyInfoPlist.pch",
        }
        for include, provider in providers.items():
            self.assertIn("#include " + include, tracer_header)
            self.assertTrue(provider.is_file(), provider)

    def test_iokit_user_provider_and_private_sdk_surface_are_explicit(self):
        self.assertTrue((ROOT / "src/powerpc/IOKitUser-514.16.50").is_dir())
        project = PROJECT.read_text(encoding="utf-8")
        self.assertIn("/System/Library/Frameworks/System.framework/PrivateHeaders", project)
        self.assertIn('"-DPRIVATE"', project)
        self.assertIn('"-D__APPLE_PRIVATE"', project)

    def test_runtime_mutations_are_source_visible_but_not_gate_actions(self):
        source = (TRACER / "USBTracer.cpp").read_text(encoding="latin-1")
        self.assertIn("KERN_KDSETBUF", source)
        self.assertIn("KERN_KDSETUP", source)
        self.assertIn("KERN_KDENABLE", source)
        self.assertIn("USB_SYSCTL", source)
        gate = GATE.read_text(encoding="utf-8")
        self.assertIn("tracer_execution=not_performed", gate)
        self.assertIn("kdebug_sysctl_mutation=not_performed", gate)
        self.assertIn("usb_debug_flags=not_modified", gate)
        self.assertNotIn("./usbtracer", gate)

    def test_manifest_and_aggregate_gate(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertFalse(data["source_mutation"])
        self.assertEqual(data["direct_links"]["IOKit.framework"]["provider"], "src/powerpc/IOKitUser-514.16.50")
        self.assertEqual(data["direct_links"]["libutil.dylib"]["provider"], "src/powerpc/libutil-21")
        self.assertIn("run_gate usbtracer", SUITE.read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
