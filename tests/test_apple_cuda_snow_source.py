"""Source/API guard for the historical AppleCuda PPC Snow dependency."""

import difflib
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/AppleCuda-110.0.2"
ACTIVE = ROOT / ACTIVE_PATH
PROJECT = "AppleCuda.pbproj/project.pbxproj"
PATCH = ROOT / "patches/AppleCuda-110.0.2-ppc-arch.patch"
MANIFEST = ROOT / "patches/AppleCuda-110.0.2-ppc-arch.json"
ACTIVE_TREE = "8ddd28d2474a1ac432fe35d31b4e6f4e253d1cb2"
UPSTREAM_TREE = "33f69b500dece2e7421b669795249076f27b426a"
UPSTREAM_COMMIT = "9ffadd585758abb84d7b2a2c9d722a991d93d29c"


def git_output(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    )


def git_object(path):
    return git_output("rev-parse", "HEAD:" + path).strip()


def git_blob(path):
    return subprocess.check_output(
        ["git", "hash-object", str(path)],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


def project_block(project, marker):
    start = project.index(marker)
    end = project.index("\n\t\t};", start)
    return project[start:end]


class AppleCudaSnowSourceTests(unittest.TestCase):
    def test_active_identity_and_upstream_blob_map(self):
        self.assertEqual(git_object(ACTIVE_PATH), ACTIVE_TREE)

        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_tree_sha"], ACTIVE_TREE)
        self.assertEqual(manifest["upstream_tree_sha"], UPSTREAM_TREE)
        self.assertEqual(manifest["upstream_commit"], UPSTREAM_COMMIT)
        self.assertEqual(
            manifest["source_class"],
            "separately-published historical PowerPC platform dependency",
        )

        blobs = manifest["upstream_blobs"]
        self.assertEqual(set(blobs), {
            "AppleCuda.cpp",
            "AppleCuda.h",
            PROJECT,
            "AppleCudaCommands.h",
            "AppleCudaHW.h",
            "AppleCudaUserClient.cpp",
            "AppleCudaUserClient.h",
            "AppleVIA6522.h",
            "IOCudaADBController.cpp",
            "IOCudaADBController.h",
        })

        for relative, expected_blob in blobs.items():
            if relative == PROJECT:
                continue
            self.assertEqual(
                git_blob(ACTIVE / relative),
                expected_blob,
                relative,
            )

    def test_project_delta_is_only_one_ppc_constraint(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        upstream_project_blob = manifest["upstream_blobs"][PROJECT]
        active = (ACTIVE / PROJECT).read_text(encoding="latin-1")

        needle = (
            "\t\t\t\tPRODUCT_NAME = AppleCuda;\n"
            "\t\t\t\tVALID_ARCHS = ppc;"
        )
        self.assertEqual(active.count(needle), 1)
        upstream = active.replace(
            needle,
            "\t\t\t\tPRODUCT_NAME = AppleCuda;",
            1,
        )
        reconstructed_blob = subprocess.check_output(
            ["git", "hash-object", "--stdin"],
            cwd=str(ROOT),
            input=upstream.encode("latin-1"),
        ).decode("ascii").strip()
        self.assertEqual(reconstructed_blob, upstream_project_blob)

        path = ACTIVE_PATH + "/" + PROJECT
        expected_patch = "".join(
            difflib.unified_diff(
                upstream.splitlines(keepends=True),
                active.splitlines(keepends=True),
                fromfile="a/" + path,
                tofile="b/" + path,
            )
        )
        self.assertEqual(PATCH.read_text(encoding="utf-8"), expected_patch)
        self.assertEqual(active.count("VALID_ARCHS = ppc;"), 1)

    def test_source_phase_and_adb_subclass_are_exact(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        phase = project_block(
            project, "\t\t089C1676FE841209C02AAC07 = {"
        )

        expected_names = (
            "AppleCuda.cpp",
            "AppleCudaUserClient.cpp",
            "IOCudaADBController.cpp",
        )
        for name in expected_names:
            self.assertIn(name, project)

        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(
            tuple(manifest["source_phase"]),
            expected_names,
        )

        controller = (
            ACTIVE / "IOCudaADBController.h"
        ).read_text(encoding="latin-1")
        self.assertIn(
            "#include <IOKit/adb/IOADBController.h>",
            controller,
        )
        self.assertIn(
            "class IOCudaADBController : public IOADBController",
            controller,
        )

        source = (ACTIVE / "AppleCuda.cpp").read_text(encoding="latin-1")
        self.assertIn("ourADBinterface = new IOCudaADBController", source)
        self.assertIn("ourADBinterface->start( this )", source)

    def test_provider_and_bundle_dependencies_are_represented(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")

        self.assertIn("<string>AppleVIADevice</string>", project)
        self.assertIn("<string>cuda</string>", project)
        self.assertIn("<key>com.apple.iokit.IOADBFamily</key>", project)
        self.assertIn("<key>com.apple.kernel.6.0</key>", project)

        via = (
            ROOT / "src/powerpc/AppleVIA-151.0.1/AppleVIA.h"
        ).read_text(encoding="latin-1")
        self.assertIn("class AppleVIADevice", via)

        system6 = (
            ROOT
            / "src/powerpc/xnu-1504.15.3/config/System.kext/"
              "PlugIns/System6.0.kext/Info.plist"
        ).read_text(encoding="latin-1")
        self.assertIn("com.apple.kernel.6.0", system6)

        # IOADBFamily has since advanced from the historical core-only
        # acceptance by restoring Apple's donor-identical PMU ADB consumer.
        # AppleCuda still depends only on the unchanged IOADB core interface.
        self.assertEqual(
            git_object("src/powerpc/IOADBFamily-6"),
            "894750c7a79597a68534e56a230e12b2e96a9443",
        )

    def test_snow_iokit_power_and_userclient_contracts_are_present(self):
        source = (ACTIVE / "AppleCuda.cpp").read_text(encoding="latin-1")
        userclient = (
            ACTIVE / "AppleCudaUserClient.cpp"
        ).read_text(encoding="latin-1")

        service = (
            ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/IOService.h"
        ).read_text(encoding="latin-1")
        root_domain = (
            ROOT
            / "src/powerpc/xnu-1504.15.3/iokit/IOKit/pwr_mgt/RootDomain.h"
        ).read_text(encoding="latin-1")
        pm = (
            ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/pwr_mgt/IOPM.h"
        ).read_text(encoding="latin-1")
        io_user = (
            ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/IOUserClient.h"
        ).read_text(encoding="latin-1")

        for symbol in (
            "registerInterrupt",
            "enableInterrupt",
            "mapDeviceMemoryWithIndex",
            "addNotification",
            "serviceMatching",
            "registerService",
        ):
            self.assertIn(symbol, source)
            self.assertIn(symbol, service)

        self.assertIn("registerPMSettingController", source)
        self.assertIn("registerPMSettingController", root_domain)
        self.assertIn("receivePowerNotification", root_domain)

        for symbol in (
            "kIOPMSettingAutoWakeSecondsKey",
            "kIOPMSettingAutoPowerSecondsKey",
            "kIOPMSettingRestartOnPowerLossKey",
            "kIOPMUMessageLegacyAutoWake",
            "kIOPMUMessageLegacyAutoPower",
            "kIOPMSleepNow",
        ):
            self.assertIn(symbol, source + userclient)
            self.assertIn(symbol, pm)

        for symbol in (
            "clientClose",
            "clientDied",
            "connectClient",
            "registerNotificationPort",
        ):
            self.assertIn("AppleCudaUserClient::" + symbol, userclient)
            self.assertIn(symbol, io_user)

        registry = (
            ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/IORegistryEntry.h"
        ).read_text(encoding="latin-1")
        self.assertIn("AppleCudaUserClient::setProperties", userclient)
        self.assertIn("setProperties", registry)

    def test_cuda_path_does_not_require_applepmu_service(self):
        combined = "\n".join(
            (ACTIVE / name).read_text(encoding="latin-1")
            for name in (
                "AppleCuda.cpp",
                "AppleCudaUserClient.cpp",
                "IOCudaADBController.cpp",
            )
        )
        for token in (
            'serviceMatching("ApplePMU")',
            "registerForPMUInterrupts",
            "sendMiscCommand",
            "deRegisterClient",
        ):
            self.assertNotIn(token, combined)


if __name__ == "__main__":
    unittest.main()
