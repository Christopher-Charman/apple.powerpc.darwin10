"""Source-only guard for PowerManagement PPC ApplePMU AutoWake restoration."""

import difflib
import hashlib
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
WORKING = ROOT / "src/powerpc/PowerManagement-211.14"
PRISTINE = ROOT / "src/releases/10.6.8/PowerManagement-211.14"
PATCH = ROOT / "patches/PowerManagement-211.14-ppc-pmu-autowake.patch"
MANIFEST = ROOT / "patches/PowerManagement-211.14-ppc-pmu-autowake.json"
FILES = (
    "pmconfigd/AutoWakeScheduler.c",
    "pmconfigd/pmconfigd.c",
)


class PowerManagementPPCPMUAutoWakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST.read_text())

    def test_exact_pristine_to_working_delta_and_patch(self):
        parts = []
        for relative in FILES:
            pristine = (PRISTINE / relative).read_text()
            working = (WORKING / relative).read_text()
            self.assertNotEqual(pristine, working, relative)
            parts.append("".join(difflib.unified_diff(
                pristine.splitlines(keepends=True),
                working.splitlines(keepends=True),
                fromfile="a/src/powerpc/PowerManagement-211.14/" + relative,
                tofile="b/src/powerpc/PowerManagement-211.14/" + relative,
            )))

        expected = "".join(parts)
        actual = PATCH.read_text()
        self.assertEqual(actual, expected)
        self.assertEqual(len(actual.encode()), self.manifest["patch_size_bytes"])
        self.assertEqual(
            hashlib.sha256(actual.encode()).hexdigest(),
            self.manifest["patch_sha256"],
        )
        self.assertEqual(
            self.manifest["source_tree_sha"],
            "e1c94ddbaaad0a053bb6b290d1bcf9da927f97b7",
        )
        self.assertEqual(
            self.manifest["upstream_commit"],
            "79f149793c566fbacc205fca3b74a6f55980bc0f",
        )
        self.assertEqual(
            self.manifest["donor_commit"],
            "1f12d5a2611eaa07298edf5cb6bd1bdd72c79367",
        )

    def test_pmu_interest_registration_is_ppc_only_and_live(self):
        source = (WORKING / "pmconfigd/pmconfigd.c").read_text()
        self.assertIn("static void PMUInterest(void *, io_service_t, natural_t, void *);", source)
        self.assertIn('IOServiceNameMatching("ApplePMU")', source)
        self.assertIn("IOServiceAddInterestNotification(", source)
        self.assertIn("kIOGeneralInterest, PMUInterest", source)
        self.assertIn(
            "AutoWakePMUInterestNotification(messageType, (UInt32)arg);",
            source,
        )
        self.assertIn("kIOPMUMessageLegacyAutoWake", source)
        self.assertIn("kIOPMUMessageLegacyAutoPower", source)

        pristine = (PRISTINE / "pmconfigd/pmconfigd.c").read_text()
        self.assertNotIn('IOServiceNameMatching("ApplePMU")', pristine)
        self.assertNotIn("static void PMUInterest(", pristine)

    def test_legacy_messages_feed_snow_queued_scheduler(self):
        source = (WORKING / "pmconfigd/AutoWakeScheduler.c").read_text()
        self.assertIn("AutoWakePMUInterestNotification", source)
        self.assertIn("kIOPMUMessageLegacyAutoWake", source)
        self.assertIn("kIOPMUMessageLegacyAutoPower", source)
        self.assertIn("IOPMSchedulePowerEvent(", source)
        self.assertIn("CFSTR(kIOPMAutoWake)", source)
        self.assertIn("CFSTR(kIOPMAutoPowerOn)", source)
        self.assertIn('CFSTR("Legacy PMU setProperties")', source)

        header = (WORKING / "pmconfigd/AutoWakeScheduler.h").read_text()
        self.assertIn(
            "AutoWakePMUInterestNotification(natural_t messageType, UInt32 messageArgument);",
            header,
        )

    def test_snow_kernel_still_defines_legacy_pmu_messages(self):
        iopm = (
            ROOT
            / "src/powerpc/xnu-1504.15.3/iokit/IOKit/pwr_mgt/IOPM.h"
        ).read_text()
        self.assertIn("kIOPMUMessageLegacyAutoWake", iopm)
        self.assertIn("kIOPMUMessageLegacyAutoPower", iopm)

    def test_power_management_bundle_inherits_ppc_capable_project_configs(self):
        project = (WORKING / "PowerManagement.xcodeproj/project.pbxproj").read_text()
        self.assertIn(
            'buildConfigurationList = 729A759D0A01F1D8000AB587 '
            '/* Build configuration list for PBXNativeTarget "Power Management Bundle" */;',
            project,
        )
        self.assertIn(
            '72D0ECD408F73D0000CCEA2F '
            '/* Build configuration list for PBXProject "PowerManagement" */',
            project,
        )
        for config_id in (
            "A60E72020CFE3809003989A7",
            "A60E720E0CFE3815003989A7",
            "72D0ECD708F73D0000CCEA2F",
        ):
            match = re.search(
                r"^\t\t" + config_id + r"\b.*?^\t\t};$",
                project,
                re.M | re.S,
            )
            self.assertIsNotNone(match, config_id)
            self.assertIn("\t\t\t\t\tppc,", match.group(0))


if __name__ == "__main__":
    unittest.main()
