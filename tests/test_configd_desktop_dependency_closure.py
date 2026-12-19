"""Regression guard for configd-293.8 desktop dependency closure."""

import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/configd-293.8"
PROJECT = ROOT / ACTIVE_PATH / "configd.xcodeproj/project.pbxproj"
MANIFEST = ROOT / "patches/configd-293.8-desktop-dependency-closure.json"
GATE = ROOT / "tools/native-configd-293.8-ppc-build.sh"
SUITE = ROOT / "tools/native-ppc-qualification-suite.sh"

ACTIVE_TREE = "a5d5687cf5a700140d240297122d9a441d80cdd6"

EXPECTED_DESKTOP_TARGETS = (
    "SystemConfiguration.framework",
    "libsystem_configuration.a",
    "IPMonitor.bundle",
    "InterfaceNamer.bundle",
    "KernelEventMonitor.a",
    "KernelEventMonitor.bundle",
    "LinkConfiguration.a",
    "LinkConfiguration.bundle",
    "NetworkIdentification.a",
    "NetworkIdentification.bundle",
    "PreferencesMonitor.a",
    "PreferencesMonitor.bundle",
    "SCMonitor",
    "configd",
    "scutil",
    "scselect",
    "scselect_10.5",
    "get-network-info",
    "set-network-info",
    "SCHelper",
    "ATconfig.bundle",
    "net-smb-conf",
    "sc_auth",
)

SOURCE_DEPENDENCIES = {
    "CoreFoundation.framework": "src/powerpc/CF-550.43",
    "IOKit.framework": "src/powerpc/IOKitUser-514.16.50",
    "Security.framework": "src/powerpc/Security-55002",
    "libedit.dylib": "src/powerpc/libedit-13",
    "libbsm.dylib": "src/powerpc/OpenBSM-21",
    "AppleTalk.framework": "src/powerpc/AppleTalk-95",
}


def git_output(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    )


def git_object(path):
    return git_output("rev-parse", "HEAD:" + path).strip()


def parse_objects(project):
    objects = {}
    current_id = None
    current = []
    depth = 0
    for line in project.splitlines():
        if current_id is None:
            match = re.match(r"\s*([0-9A-F]{24}) /\*.*\*/ = \{", line)
            if match:
                current_id = match.group(1)
                current = [line]
                depth = line.count("{") - line.count("}")
        else:
            current.append(line)
            depth += line.count("{") - line.count("}")
            if depth == 0:
                objects[current_id] = "\n".join(current)
                current_id = None
                current = []
    return objects


def config_list_for_target(project, target_name):
    pattern = re.compile(
        r"([0-9A-F]{24}) /\* Build configuration list for PBXNativeTarget \""
        + re.escape(target_name)
        + r"\" \*/"
    )
    match = pattern.search(project)
    if not match:
        raise AssertionError("missing configuration list for " + target_name)
    return match.group(1)


def config_ids_from_list(block):
    return re.findall(r"([0-9A-F]{24}) /\* (?:Debug|Release) \*/", block)


class ConfigdDesktopDependencyClosureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = PROJECT.read_text(encoding="utf-8")
        cls.objects = parse_objects(cls.project)

    def test_active_configd_tree_is_unchanged(self):
        self.assertEqual(git_object(ACTIVE_PATH), ACTIVE_TREE)

    def test_accepted_desktop_configs_do_not_use_appleinternal_xcconfigs(self):
        config_ids = []
        for target in EXPECTED_DESKTOP_TARGETS:
            list_id = config_list_for_target(self.project, target)
            config_ids.extend(config_ids_from_list(self.objects[list_id]))
        self.assertEqual(len(config_ids), 46)
        self.assertEqual(len(set(config_ids)), 46)

        for config_id in config_ids:
            block = self.objects[config_id]
            self.assertNotIn("baseConfigurationReference", block, config_id)
            self.assertNotIn("AspenSDK.xcconfig", block, config_id)
            self.assertNotIn("IndigoSDK.xcconfig", block, config_id)

        self.assertIn("AspenSDK.xcconfig", self.project)
        self.assertIn("IndigoSDK.xcconfig", self.project)

    def test_ppp_inputs_are_provided_by_active_snow_ppp_source(self):
        provider = ROOT / "src/powerpc/ppp-412.5/Controller"
        for name in ("ppp_msg.h", "pppcontroller_types.h", "pppcontroller.defs"):
            self.assertTrue((provider / name).is_file(), name)

        connection = (
            ROOT / ACTIVE_PATH / "SystemConfiguration.fproj/SCNetworkConnection.c"
        ).read_text(encoding="latin-1")
        reachability = (
            ROOT / ACTIVE_PATH / "SystemConfiguration.fproj/SCNetworkReachability.c"
        ).read_text(encoding="latin-1")
        defs = (
            ROOT / ACTIVE_PATH / "SystemConfiguration.fproj/pppcontroller.defs"
        ).read_text(encoding="latin-1")

        self.assertIn("#include <ppp/ppp_msg.h>", connection)
        self.assertIn("#include <ppp/pppcontroller_types.h>", connection)
        self.assertIn("#include <ppp/ppp_msg.h>", reachability)
        self.assertIn("#import <ppp/pppcontroller.defs>", defs)

    def test_desktop_external_source_dependencies_are_present(self):
        for product, path in SOURCE_DEPENDENCIES.items():
            subprocess.check_call(
                ["git", "cat-file", "-e", "HEAD:" + path],
                cwd=str(ROOT),
            )
            self.assertIn(product, self.project if product != "AppleTalk.framework" else (
                ROOT / ACTIVE_PATH / "Plugins/ATconfig/atconfig.c"
            ).read_text(encoding="latin-1"))

        appletalk_makefile = (
            ROOT / "src/powerpc/AppleTalk-95/Makefile"
        ).read_text(encoding="latin-1")
        self.assertIn("NAME = AppleTalk", appletalk_makefile)
        self.assertIn("PROJECT_TYPE = Framework", appletalk_makefile)

    def test_sdk_only_boundaries_are_explicit(self):
        scmonitor = (
            ROOT / ACTIVE_PATH / "SCMonitor/monitor.c"
        ).read_text(encoding="latin-1")
        self.assertIn("#include <ApplicationServices/ApplicationServices.h>", scmonitor)
        self.assertIn("ApplicationServices.framework", self.project)
        self.assertIn(
            "$(SYSTEM_LIBRARY_DIR)/Frameworks/System.framework/PrivateHeaders",
            self.project,
        )

        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        sdk = manifest["external_dependencies"]["snow_sdk_interface"]
        self.assertIn("ApplicationServices.framework", sdk)
        self.assertIn("System.framework/PrivateHeaders", sdk)

    def test_manifest_locks_dependency_classification(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["active_tree"], ACTIVE_TREE)
        self.assertEqual(manifest["active_source_mutation"], "none")
        self.assertEqual(manifest["accepted_desktop_target_count"], 23)
        self.assertEqual(manifest["accepted_desktop_configuration_count"], 46)
        self.assertFalse(
            manifest["appleinternal_xcconfigs"][
                "accepted_desktop_configs_use_base_xcconfig"
            ]
        )
        self.assertEqual(
            manifest["ppp_dependency"]["provider_component"], "ppp-412.5"
        )
        self.assertEqual(
            manifest["external_dependencies"]["source_represented"],
            SOURCE_DEPENDENCIES,
        )

    def test_native_gate_covers_complete_desktop_target_set(self):
        gate = GATE.read_text(encoding="utf-8")
        for target in EXPECTED_DESKTOP_TARGETS:
            self.assertIn(target, gate)
        for token in (
            "NATIVE_CONFIGD_293_8_PPC_BUILD",
            "SDKROOT=macosx10.6",
            "MACOSX_DEPLOYMENT_TARGET=10.6",
            "ARCHS=ppc",
            "VALID_ARCHS=ppc",
            "summary.tsv",
            "SystemConfiguration",
            "configd",
            "scutil",
        ):
            self.assertIn(token, gate)
        for forbidden in (
            " install",
            "xcodebuild install",
            "launchctl",
            "networksetup",
            "scutil --",
            "kextload",
            "reboot",
            "shutdown",
        ):
            self.assertNotIn(forbidden, gate)

        suite = SUITE.read_text(encoding="utf-8")
        self.assertIn("tools/native-configd-293.8-ppc-build.sh", suite)


if __name__ == "__main__":
    unittest.main()
