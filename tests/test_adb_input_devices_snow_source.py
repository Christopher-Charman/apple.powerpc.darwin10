"""Source/API guard for the promoted ADB keyboard, mouse and button KEXTs."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "patches/adb-input-devices-ppc.json"

COMPONENTS = {
    "AppleADBKeyboard": {
        "active": "src/powerpc/AppleADBKeyboard-239.1",
        "donor": "src/releases/10.5.8/AppleADBKeyboard-239.1",
        "tree": "c22c0d91293563cef2615e4b338a7d95583aadd5",
        "donor_tree": "851143a7adf05b08081bf155eb77beb4ef3e84cd",
        "project": "AppleADBKeyboard.pbproj/project.pbxproj",
    },
    "AppleADBMouse": {
        "active": "src/powerpc/AppleADBMouse-212",
        "donor": "src/releases/10.5.8/AppleADBMouse-212",
        "tree": "fc8eca7073514860946aa63d49524ed46437c90a",
        "donor_tree": "1c1bd6d9dcc0161540bd165f2340b98c67075188",
        "project": "AppleADBMouse.pbproj/project.pbxproj",
    },
    "AppleADBButtons": {
        "active": "src/powerpc/AppleADBButtons-300",
        "donor": "src/releases/10.5.8/AppleADBButtons-300",
        "tree": "c979fa81a8d43ee407daed5ebc2a63c213814efe",
        "donor_tree": "ddc1d80742f119469e93fb230ef19044e520ed08",
        "project": "AppleADBButtons.xcodeproj/project.pbxproj",
    },
}


def git_output(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    )


def git_object(path):
    return git_output("rev-parse", "HEAD:" + path).strip()


def tree_blobs(path):
    result = {}
    for line in git_output("ls-tree", "-r", "HEAD:" + path).splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[name] = (mode, sha)
    return result


def exact_block(source, marker):
    start = source.index(marker)
    end = source.index("\n\t\t};", start)
    return source[start:end]


class ADBInputDevicePromotionTests(unittest.TestCase):
    def test_tree_identity_and_project_only_mutation(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(
            manifest["acceptance_base_powerpc_commit"],
            "258338918d380fce43c1d05193301b3e37694876",
        )
        for name, meta in COMPONENTS.items():
            self.assertEqual(git_object(meta["active"]), meta["tree"], name)
            self.assertEqual(git_object(meta["donor"]), meta["donor_tree"], name)
            active = tree_blobs(meta["active"])
            donor = tree_blobs(meta["donor"])
            self.assertEqual(set(active), set(donor), name)
            changed = {path for path in active if active[path] != donor[path]}
            self.assertEqual(changed, {meta["project"]}, name)
            for path in active:
                if path.endswith((".c", ".cpp", ".h", ".m", ".mm", ".s", ".S")):
                    self.assertEqual(active[path], donor[path], name + ":" + path)

    def test_ppc_build_policy_is_exact(self):
        keyboard = (ROOT / COMPONENTS["AppleADBKeyboard"]["active"] / COMPONENTS["AppleADBKeyboard"]["project"]).read_text(encoding="latin-1")
        mouse = (ROOT / COMPONENTS["AppleADBMouse"]["active"] / COMPONENTS["AppleADBMouse"]["project"]).read_text(encoding="latin-1")
        buttons = (ROOT / COMPONENTS["AppleADBButtons"]["active"] / COMPONENTS["AppleADBButtons"]["project"]).read_text(encoding="latin-1")
        self.assertEqual(keyboard.count("VALID_ARCHS = ppc;"), 1)
        self.assertEqual(mouse.count("VALID_ARCHS = ppc;"), 1)
        self.assertIn("PRODUCT_NAME = AppleADBKeyboard;\n\t\t\t\tVALID_ARCHS = ppc;", keyboard)
        self.assertIn("PRODUCT_NAME = AppleADBMouse;\n\t\t\t\tVALID_ARCHS = ppc;", mouse)
        config_ids = (
            "843E45530B96B6CF00983159",
            "843E45540B96B6CF00983159",
            "843E45550B96B6CF00983159",
        )
        self.assertEqual(buttons.count("VALID_ARCHS = ppc;"), 3)
        for ident, cfg_name in zip(config_ids, ("Development", "Deployment", "Default")):
            block = exact_block(buttons, "\t\t" + ident + " /* " + cfg_name + " */ = {")
            self.assertIn("MODULE_NAME = com.apple.driver.AppleADBButtons;", block)
            self.assertIn("PRODUCT_NAME = AppleADBButtons;", block)
            self.assertEqual(block.count("VALID_ARCHS = ppc;"), 1)

    def test_bundle_personalities_and_runtime_families_remain_intact(self):
        for name, meta in COMPONENTS.items():
            project = (ROOT / meta["active"] / meta["project"]).read_text(encoding="latin-1")
            self.assertIn("<string>IOADBDevice</string>", project, name)
            self.assertIn("<key>com.apple.iokit.IOADBFamily</key>", project, name)
            self.assertIn("<key>com.apple.iokit.IOHIDSystem</key>", project, name)
            self.assertIn("<key>com.apple.kernel.iokit</key>", project, name)
            self.assertIn("<key>com.apple.kernel.libkern</key>", project, name)
            self.assertIn("<key>com.apple.kernel.mach</key>", project, name)

    def test_active_ioadb_device_exposes_every_consumed_device_method(self):
        header = (
            ROOT / "src/powerpc/IOADBFamily-6/IOKit/adb/IOADBDevice.h"
        ).read_text(encoding="latin-1")
        for method in (
            "seizeForClient",
            "releaseFromClient",
            "readRegister",
            "writeRegister",
            "handlerID",
            "defaultHandlerID",
            "setHandlerID",
        ):
            self.assertIn(method, header)

    def test_snow_hid_superclass_contracts_are_present(self):
        hid = ROOT / "src/powerpc/IOHIDFamily-315.7.16/IOHIDSystem/IOKit/hidsystem"
        keyboard = (hid / "IOHIKeyboard.h").read_text(encoding="latin-1")
        pointing = (hid / "IOHIPointing.h").read_text(encoding="latin-1")
        self.assertIn("class IOHIKeyboard : public IOHIDevice", keyboard)
        for method in (
            "dispatchKeyboardEvent", "setParamProperties", "start", "stop",
            "free", "open", "setAlphaLockFeedback", "setNumLockFeedback",
            "doesKeyLock", "setDeviceFlags",
        ):
            self.assertIn(method, keyboard)
        self.assertIn("class IOHIPointing : public IOHIDevice", pointing)
        for method in (
            "dispatchRelativePointerEvent", "setParamProperties", "start",
            "free", "buttonCount", "resolution",
        ):
            self.assertIn(method, pointing)

    def test_keyboard_mouse_buttons_service_edges_close_with_snow_ioservice(self):
        keyboard = (
            ROOT / "src/powerpc/AppleADBKeyboard-239.1/AppleADBKeyboard.cpp"
        ).read_text(encoding="latin-1")
        mouse = (
            ROOT / "src/powerpc/AppleADBMouse-212/AppleADBMouse.cpp"
        ).read_text(encoding="latin-1")
        buttons = (
            ROOT / "src/powerpc/AppleADBButtons-300/AppleADBButtons.cpp"
        ).read_text(encoding="latin-1")
        service = (
            ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/IOService.h"
        ).read_text(encoding="latin-1")
        registry = (
            ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/IORegistryEntry.h"
        ).read_text(encoding="latin-1")
        self.assertIn('OSSymbol::withCString("get_last_keydown")', keyboard)
        self.assertIn('serviceMatching("AppleADBKeyboard")', mouse)
        self.assertIn("_pADBKeyboard->callPlatformFunction(_gettime", mouse)
        self.assertIn('serviceMatching("AppleADBKeyboard")', buttons)
        self.assertIn("gIOPublishNotification", buttons)
        self.assertIn("gIOTerminatedNotification", buttons)
        for api in (
            "waitForService", "serviceMatching", "addNotification",
            "callPlatformFunction",
        ):
            self.assertIn(api, service)
        self.assertIn("fromPath", registry)

    def test_pmu_service_remains_outside_acceptance(self):
        combined = "\n".join(
            (ROOT / path).read_text(encoding="latin-1")
            for path in (
                "src/powerpc/AppleADBKeyboard-239.1/AppleADBKeyboard.cpp",
                "src/powerpc/AppleADBMouse-212/AppleADBMouse.cpp",
                "src/powerpc/AppleADBButtons-300/AppleADBButtons.cpp",
            )
        )
        self.assertIn("via-pmu", combined)
        self.assertNotIn('serviceMatching("ApplePMU")', combined)
        self.assertNotIn("registerForPMUInterrupts(", combined)
        self.assertNotIn("sendMiscCommand(", combined)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertFalse(manifest["pmu_boundary"]["accepted"])


if __name__ == "__main__":
    unittest.main()
