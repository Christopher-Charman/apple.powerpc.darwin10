"""Source/API guard for the Snow Leopard PowerPC AppleSym8xx port."""

import difflib
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_PATH = "src/powerpc/AppleSym8xx-122.3.1"
DONOR_PATH = "src/releases/10.5.8/AppleSym8xx-122.3.1"
ACTIVE = ROOT / ACTIVE_PATH
DONOR = ROOT / DONOR_PATH
PARALLEL = ROOT / "src/powerpc/IOSCSIParallelFamily-211.0.0"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
PROJECT = "AppleSym8xx.xcodeproj/project.pbxproj"
MANIFEST = ROOT / "patches/AppleSym8xx-122.3.1-snow-scsi-port.json"
PATCH = ROOT / "patches/AppleSym8xx-122.3.1-snow-scsi-port.patch"

ACTIVE_TREE = "8906d50751568ef223da866741dd97c2a3a8e346"
DONOR_TREE = "664ce404178bc76400fe72118bc613cddebf6fa7"

CHANGED = {
    PROJECT,
    "Sym8xxClient.cpp",
    "Sym8xxController.h",
    "Sym8xxExecute.cpp",
    "Sym8xxInit.cpp",
    "Sym8xxSRB.h",
}

UNCHANGED_HARDWARE = {
    "AppleSym8xx.pbproj/project.pbxproj",
    "Sym8xxInterface.h",
    "Sym8xxMisc.cpp",
    "Sym8xxRegs.h",
    "Sym8xxScript.h",
    "Sym8xxScript.lis",
    "Sym8xxScript.ss",
    "nasmpb",
}


def git_output(*args):
    return subprocess.check_output(
        ["git"] + list(args),
        cwd=str(ROOT),
        universal_newlines=True,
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


def function_body(source, marker):
    start = source.index(marker)
    brace = source.index("{", start)
    depth = 0
    for index in range(brace, len(source)):
        if source[index] == "{":
            depth += 1
        elif source[index] == "}":
            depth -= 1
            if depth == 0:
                return source[brace + 1:index]
    raise AssertionError("unclosed function: " + marker)


class AppleSym8xxSnowSourceTests(unittest.TestCase):
    def test_tree_identity_and_exact_donor_delta(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

        self.assertEqual(git_object(ACTIVE_PATH), ACTIVE_TREE)
        self.assertEqual(git_object(DONOR_PATH), DONOR_TREE)
        self.assertEqual(manifest["source_tree_sha"], ACTIVE_TREE)
        self.assertEqual(manifest["recovered_source_tree_sha"], DONOR_TREE)

        active = tree_blobs(ACTIVE_PATH)
        donor = tree_blobs(DONOR_PATH)

        self.assertEqual(set(active), set(donor))
        changed = {path for path in active if active[path] != donor[path]}
        self.assertEqual(changed, CHANGED)

        for path in UNCHANGED_HARDWARE:
            self.assertEqual(active[path], donor[path], path)

    def test_patch_is_exact_donor_to_active_delta(self):
        expected = []
        for relative in (
            PROJECT,
            "Sym8xxClient.cpp",
            "Sym8xxController.h",
            "Sym8xxExecute.cpp",
            "Sym8xxInit.cpp",
            "Sym8xxSRB.h",
        ):
            donor = (DONOR / relative).read_text(encoding="latin-1")
            active = (ACTIVE / relative).read_text(encoding="latin-1")
            path = ACTIVE_PATH + "/" + relative
            expected.append(
                "".join(
                    difflib.unified_diff(
                        donor.splitlines(keepends=True),
                        active.splitlines(keepends=True),
                        fromfile="a/" + path,
                        tofile="b/" + path,
                    )
                )
            )

        self.assertEqual(PATCH.read_text(encoding="utf-8"), "".join(expected))

    def test_snow_parallel_controller_boundary_replaces_legacy_command_abi(self):
        header = (ACTIVE / "Sym8xxController.h").read_text(encoding="latin-1")
        client = (ACTIVE / "Sym8xxClient.cpp").read_text(encoding="latin-1")
        execute = (ACTIVE / "Sym8xxExecute.cpp").read_text(encoding="latin-1")
        init = (ACTIVE / "Sym8xxInit.cpp").read_text(encoding="latin-1")
        combined = "\n".join((header, client, execute, init))

        self.assertIn(
            "class Sym8xxSCSIController : public IOSCSIParallelInterfaceController",
            header,
        )
        self.assertIn(
            "<IOKit/scsi/IOSCSIParallelInterfaceController.h>",
            header,
        )

        for stale in (
            "IOSCSIParallelController",
            "IOSCSIParallelCommand",
            "IOSCSIParallelInterface.h",
            "SCSIControllerInfo",
            "SCSICDBInfo",
            "SCSIResults",
            "SCSINegotiationResults",
        ):
            self.assertNotIn(stale, combined)

        family_header = (
            PARALLEL / "IOSCSIParallelInterfaceController.h"
        ).read_text(encoding="latin-1")

        required = (
            "ReportHBAConstraints",
            "ReportHBAHighestLogicalUnitNumber",
            "DoesHBASupportSCSIParallelFeature",
            "InitializeTargetForID",
            "ReportInitiatorIdentifier",
            "ReportHighestSupportedDeviceID",
            "ReportMaximumTaskCount",
            "ReportHBASpecificTaskDataSize",
            "ReportHBASpecificDeviceDataSize",
            "DoesHBAPerformDeviceManagement",
            "InitializeController",
            "TerminateController",
            "StartController",
            "StopController",
            "HandleInterruptRequest",
            "ProcessParallelTask",
            "InitializeDMASpecification",
        )
        for symbol in required:
            self.assertIn(symbol, header)
            self.assertIn(symbol, family_header)

    def test_public_task_management_boundary_matches_snow_211_callbacks(self):
        client = (ACTIVE / "Sym8xxClient.cpp").read_text(encoding="latin-1")
        family = (
            PARALLEL / "IOSCSIParallelInterfaceController.cpp"
        ).read_text(encoding="latin-1")

        requests = (
            "AbortTaskRequest",
            "AbortTaskSetRequest",
            "ClearACARequest",
            "ClearTaskSetRequest",
            "LogicalUnitResetRequest",
            "TargetResetRequest",
        )
        for request in requests:
            body = function_body(
                client,
                "Sym8xxSCSIController::" + request,
            )
            self.assertIn(
                "return kSCSIServiceResponse_FUNCTION_REJECTED;",
                body,
            )

        completions = (
            "CompleteAbortTask",
            "CompleteAbortTaskSet",
            "CompleteClearACA",
            "CompleteClearTaskSet",
            "CompleteLogicalUnitReset",
            "CompleteTargetReset",
        )
        for completion in completions:
            body = function_body(
                family,
                "IOSCSIParallelInterfaceController::" + completion,
            )
            self.assertEqual(body.strip(), "")

    def test_family_managed_autosense_and_parallel_task_completion(self):
        execute = (ACTIVE / "Sym8xxExecute.cpp").read_text(encoding="latin-1")
        family = (
            PARALLEL / "IOSCSIParallelInterfaceController.cpp"
        ).read_text(encoding="latin-1")

        self.assertNotIn("Sym8xxCheckRequestSense", execute)
        autosense = function_body(
            family,
            "IOSCSIParallelInterfaceController::DoesHBAPerformAutoSense",
        )
        self.assertIn("return false;", autosense)

        for token in (
            "SetSCSIParallelFeatureNegotiationResult",
            "SetRealizedDataTransferCount",
            "CompleteParallelTask",
            "kSCSIServiceResponse_TASK_COMPLETE",
            "kSCSITaskStatus_DeviceNotResponding",
            "kSCSITaskStatus_DeliveryFailure",
        ):
            self.assertIn(token, execute)

    def test_hba_task_storage_and_dma_are_snow_owned_and_32_bit(self):
        client = (ACTIVE / "Sym8xxClient.cpp").read_text(encoding="latin-1")
        init = (ACTIVE / "Sym8xxInit.cpp").read_text(encoding="latin-1")
        task = (PARALLEL / "SCSIParallelTask.cpp").read_text(encoding="latin-1")

        for token in (
            "GetHBADataPointer",
            "GetHBADataDescriptor",
            "GetDMACommand",
            "prepare (",
            "gen32IOVMSegments",
            "dmaCommand->complete",
            "kIODMACommandOutputHost32",
            "IODMACommand::kMapped",
            "kSym8xxMaximumSegmentByteCount 0x00ffffffU",
            "kSym8xxMaximumDataSegments    64U",
        ):
            self.assertIn(token, client)

        self.assertNotIn("IOBigMemoryCursor", client + init)
        self.assertNotIn("IOMemoryDescriptor::withAddress", client + init)

        self.assertIn("kIOMemoryPhysicallyContiguous", task)
        self.assertIn("inTaskWithPhysicalMask", task)
        self.assertIn("buffer->prepare", task)

        for token in (
            "regsPhysical > 0xffffffffULL",
            "ramPhysical > 0xffffffffULL",
            "adapterAddress > 0xffffffffULL",
        ):
            self.assertIn(token, init)

        self.assertIn(
            "physicalAddress > 0xffffffffULL",
            client,
        )

    def test_script_hardware_tag_and_bus_reset_contract_is_preserved(self):
        client = (ACTIVE / "Sym8xxClient.cpp").read_text(encoding="latin-1")
        execute = (ACTIVE / "Sym8xxExecute.cpp").read_text(encoding="latin-1")
        interface = (ACTIVE / "Sym8xxInterface.h").read_text(encoding="latin-1")

        self.assertIn("#define MIN_SCSI_TAG", interface)
        self.assertIn("#define MAX_SCSI_TAG", interface)
        self.assertIn(
            "for ( tag = MIN_SCSI_TAG; tag < MAX_SCSI_TAG; tag++ )",
            client,
        )
        self.assertIn(
            "tag = ( ( UInt32 ) srb->target << 3 ) | srb->lun;",
            client,
        )
        self.assertIn("srb->nexus.tag = ( UInt8 ) tag;", client)

        self.assertIn("HandleInterruptRequest", execute)
        self.assertIn("NotifyClientsOfBusReset", execute)
        self.assertIn("Sym8xxAbortScript", execute)

    def test_lifecycle_releases_maps_and_partial_initialization(self):
        init = (ACTIVE / "Sym8xxInit.cpp").read_text(encoding="latin-1")

        self.assertIn("if ( Sym8xxInit() == false )", init)
        self.assertIn("TerminateController();", init)
        self.assertIn("ioMapRam->release();", init)
        self.assertIn("ioMapRegs->release();", init)
        self.assertIn("IOFreeContiguous( adapter, page_size );", init)
        self.assertIn("GetWorkLoop()->enableAllInterrupts();", init)

    def test_project_is_ppc32_and_declares_snow_parallel_family(self):
        project = (ACTIVE / PROJECT).read_text(encoding="latin-1")

        self.assertEqual(
            sum(
                line.strip() == "VALID_ARCHS = ppc;"
                for line in project.splitlines()
            ),
            3,
        )

        for bundle in (
            "com.apple.iokit.IOPCIFamily",
            "com.apple.iokit.IOSCSIFamily",
            "com.apple.iokit.IOSCSIParallelFamily",
        ):
            self.assertIn("<key>" + bundle + "</key>", project)

        self.assertIn(
            "<key>com.apple.iokit.IOSCSIParallelFamily</key>\n"
            "\t\t<string>2.1.1</string>",
            project,
        )
        self.assertIn("<string>IOPCIDevice</string>", project)
        self.assertIn("<string>apple53C8xx</string>", project)

        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["architecture"]["abi"], "PPC32 only")
        self.assertEqual(
            manifest["architecture"]["maximum_segment_byte_count"],
            0x00FFFFFF,
        )


if __name__ == "__main__":
    unittest.main()
