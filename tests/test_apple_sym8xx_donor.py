"""Source-only contract for the Leopard AppleSym8xx SCSI donor."""

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SYM = ROOT / "src/releases/10.5.8/AppleSym8xx-122.3.1"


class AppleSym8xxDonorTests(unittest.TestCase):
    def test_exact_tree_identity(self):
        tree = subprocess.check_output(
            ["git", "rev-parse", "HEAD:src/releases/10.5.8/AppleSym8xx-122.3.1"],
            cwd=str(ROOT),
            universal_newlines=True,
        ).strip()
        self.assertEqual(tree, "664ce404178bc76400fe72118bc613cddebf6fa7")

    def test_scsi_and_pci_contract(self):
        header = (SYM / "Sym8xxController.h").read_text(encoding="latin-1")
        init = (SYM / "Sym8xxInit.cpp").read_text(encoding="latin-1")
        project = (SYM / "AppleSym8xx.xcodeproj/project.pbxproj").read_text(
            encoding="latin-1"
        )

        self.assertIn(
            "class Sym8xxSCSIController : public IOSCSIParallelController",
            header,
        )
        self.assertIn("IOPCIDevice", header)
        self.assertIn("IOSCSIParallelInterface", header)
        self.assertIn("provider = (IOPCIDevice *)forProvider", init)
        self.assertIn("Sym8xxInitPCI", init)
        self.assertIn("com.apple.iokit.IOPCIFamily", project)
        self.assertIn("com.apple.iokit.IOSCSIFamily", project)
        self.assertIn("apple53C8xx", project)

    def test_controller_script_and_request_paths_exist(self):
        execute = (SYM / "Sym8xxExecute.cpp").read_text(encoding="latin-1")
        client = (SYM / "Sym8xxClient.cpp").read_text(encoding="latin-1")
        regs = (SYM / "Sym8xxRegs.h").read_text(encoding="latin-1")

        self.assertIn("Sym8xxProcessInterrupt", execute)
        self.assertIn("Sym8xxCompleteSRB", execute)
        self.assertIn("IOSCSIParallelCommand", client)
        self.assertIn("kChipIdSym875", regs)
        self.assertIn("kChipIdSym895", regs)
        self.assertIn("kChipIdSym896", regs)


if __name__ == "__main__":
    unittest.main()
