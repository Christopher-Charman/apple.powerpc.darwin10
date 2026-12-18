"""Follow-on Snow PPC32 acceptance for IOPCCardFamily ApplePMUPCCardEject."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DONOR = ROOT / "src/releases/10.5.8/IOPCCardFamily-48"
ACTIVE = ROOT / "src/powerpc/IOPCCardFamily-48"
PROJECT = "IOPCCardFamily.xcodeproj/project.pbxproj"
MANIFEST = ROOT / "patches/IOPCCardFamily-48-pmu-eject-ppc.json"
PATCH = ROOT / "patches/IOPCCardFamily-48-pmu-eject-ppc.patch"
OLD_MANIFEST = ROOT / "patches/IOPCCardFamily-48-ppc-arch.json"
PMU_CONTRACT = ROOT / "docs/provenance/ApplePMU-snow-client-contract.md"
GATE = ROOT / "tools/native-iopccardfamily-48-pmu-eject-ppc-build.sh"

DONOR_TREE = "01c7f3bab1a4e9e34c44b4cfcbd645c8857e6c0e"
PRIOR_CORE_TREE = "9c7ac5d4e1e7df1df2bdbd7c3359712d3b967f28"
ACTIVE_TREE = "75915bc4513fc6421a97c4d4f6c0601af403e807"
CONFIGS = (
    "5929272508984A5300AC020E",
    "5929272608984A5300AC020E",
    "5929272708984A5300AC020E",
)


def git_output(*args):
    return subprocess.check_output(
        ["git", *args], cwd=str(ROOT), universal_newlines=True
    ).strip()


def tree_blobs(treeish):
    out = {}
    for line in git_output("ls-tree", "-r", treeish).splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            out[name] = (mode, sha)
    return out


def config_block(project, ident):
    start = project.index("\t\t" + ident + " /*")
    end = project.index("\n\t\t};", start) + len("\n\t\t};")
    return project[start:end]


class PMUPCCardEjectTests(unittest.TestCase):
    def test_donor_is_immutable_and_current_delta_is_project_only(self):
        self.assertEqual(
            git_output("rev-parse", "HEAD:src/releases/10.5.8/IOPCCardFamily-48"),
            DONOR_TREE,
        )
        self.assertEqual(
            git_output("rev-parse", "HEAD:src/powerpc/IOPCCardFamily-48"),
            ACTIVE_TREE,
        )
        donor = tree_blobs("HEAD:src/releases/10.5.8/IOPCCardFamily-48")
        active = tree_blobs("HEAD:src/powerpc/IOPCCardFamily-48")
        self.assertEqual(set(donor), set(active))
        self.assertEqual({p for p in active if active[p] != donor[p]}, {PROJECT})
        for path in active:
            if path.endswith((".c", ".cpp", ".h", ".s", ".S", ".plist")):
                self.assertEqual(active[path], donor[path], path)

    def test_eject_target_is_explicit_ppc32(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for ident in CONFIGS:
            block = config_block(project, ident)
            self.assertIn("PRODUCT_NAME = ApplePMUPCCardEject;", block)
            self.assertIn("ARCHS = ppc;", block)
            self.assertIn("VALID_ARCHS = ppc;", block)

    def test_superclass_and_snow_service_contracts_close(self):
        eject_h = (ACTIVE / "pccard/IOPCCardEjectController.h").read_text(
            encoding="latin-1"
        )
        eject_cpp = (ACTIVE / "modules/IOPCCardEjectController.cpp").read_text(
            encoding="latin-1"
        )
        pmu_cpp = (ACTIVE / "pmueject/ApplePMUPCCardEject.cpp").read_text(
            encoding="latin-1"
        )
        service = (
            ROOT / "src/powerpc/xnu-1504.15.3/iokit/IOKit/IOService.h"
        ).read_text(encoding="latin-1")
        pci = (
            ROOT / "src/powerpc/IOPCIFamily-144/IOKit/pci/IOPCIDevice.h"
        ).read_text(encoding="latin-1")

        self.assertIn("class IOPCCardEjectController : public IOService", eject_h)
        for token in ("requestCardEjection", "ejectCard"):
            self.assertIn(token, eject_h)
            self.assertIn("IOPCCardEjectController::" + token, eject_cpp)
        self.assertIn("OSDynamicCast(IOPCIDevice, provider)", pmu_cpp)
        self.assertIn("class IOPCIDevice : public IOService", pci)
        for token in ("waitForService", "serviceMatching", "callPlatformFunction"):
            self.assertIn(token, service)

    def test_pmu_client_abi_matches_accepted_contract(self):
        cpp = (ACTIVE / "pmueject/ApplePMUPCCardEject.cpp").read_text(
            encoding="latin-1"
        )
        contract = PMU_CONTRACT.read_text(encoding="utf-8")
        for token in (
            "registerForPMUInterrupts",
            "deRegisterClient",
            "sendMiscCommand",
        ):
            self.assertIn(token, cpp)
            self.assertIn(token, contract)
        for field in (
            "int \tcommand;",
            "IOByteCount sLength;",
            "UInt8 *\tsBuffer;",
            "IOByteCount *rLength;",
            "UInt8 * \trBuffer;",
        ):
            self.assertIn(field, cpp)
        self.assertIn("#define kPMUpcmcia\t0x04", cpp)
        self.assertIn("#define kPMUDoPCMCIAEject 0x4C", cpp)
        self.assertIn("localSendMiscCommand(kPMUDoPCMCIAEject, 1, &pmuSocket)", cpp)
        self.assertIn("buffer[0]", cpp)
        self.assertIn("buffer[1]", cpp)

    def test_personality_and_optional_target_boundary_are_preserved(self):
        plist = (ACTIVE / "Info-ApplePMUPCCardEject.plist").read_text(
            encoding="latin-1"
        )
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")
        for token in (
            "<string>ApplePMUPCCardEject</string>",
            "<string>IOPCCardEjectController</string>",
            "<string>IOPCIDevice</string>",
            "<key>AAPL,pmu-socket-number</key>",
        ):
            self.assertIn(token, plist)
        dependency_start = project.index("/* Begin PBXTargetDependency section */")
        dependency_end = project.index("/* End PBXTargetDependency section */")
        dependency = project[dependency_start:dependency_end]
        self.assertNotIn("ApplePMUPCCardEject", dependency)

    def test_acceptance_lineage_is_explicit(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["immutable_donor_tree_sha"], DONOR_TREE)
        self.assertEqual(manifest["prior_core_acceptance_tree_sha"], PRIOR_CORE_TREE)
        self.assertEqual(manifest["active_tree_sha"], ACTIVE_TREE)
        self.assertEqual(manifest["target"]["architecture"], "ppc")
        self.assertFalse(manifest["target"]["aggregate_dependency"])

        old = json.loads(OLD_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(old["source_tree_sha"], PRIOR_CORE_TREE)
        self.assertTrue(
            any(
                item.startswith("ApplePMUPCCardEject")
                for item in old["architecture"]["excluded_targets_or_configurations"]
            )
        )

    def test_source_graph_pins_current_active_tree(self):
        graph = (ROOT / "tools/verify_source_graph.py").read_text(encoding="utf-8")
        self.assertIn(
            "'src/powerpc/IOPCCardFamily-48': ('" + ACTIVE_TREE + "', 82),",
            graph,
        )

    def test_cumulative_patch_replays_against_donor(self):
        subprocess.check_call(
            [
                "git",
                "apply",
                "--check",
                "--directory=src/releases/10.5.8/IOPCCardFamily-48",
                str(PATCH),
            ],
            cwd=str(ROOT),
        )

    def test_native_gate_is_compile_link_only(self):
        gate = GATE.read_text(encoding="utf-8")
        for token in (
            "NATIVE_IOPCCARDFAMILY_48_PMU_EJECT_PPC_BUILD",
            "-target ApplePMUPCCardEject",
            "SDKROOT=macosx10.6",
            "MACOSX_DEPLOYMENT_TARGET=10.6",
            "ARCHS=ppc",
            "VALID_ARCHS=ppc",
            "ApplePMUPCCardEject.kext",
            "NATIVE_IOPCCARDFAMILY_48_PMU_EJECT_PPC_BUILD_PASS",
        ):
            self.assertIn(token, gate)
        for forbidden in ("kextload", "kextutil", "kmutil", "launchctl"):
            self.assertNotIn(forbidden, gate)


if __name__ == "__main__":
    unittest.main()
