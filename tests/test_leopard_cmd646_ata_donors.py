"""Source contracts for the public CMD646 root/controller pair."""

import configparser
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE_ROOT = ROOT / "src/releases/10.5.1/drvAppleCMD646Root-104.2.2"
HISTORICAL_PATH = "historical/10.5/CMD646ATA/CMD646ATA-107.3.1"

ROOT_TREE = "270875f3babaed99d15f944dbd508330f27fe69d"
CONTROLLER_COMMIT = "044bc62b3ccca29bcdba9c6033450ceee4d251da"
CONTROLLER_TREE = "ab338ff32772b2ab8061700e0f59c56ca439a39b"


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD:" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


class LeopardCMD646ATADonorTests(unittest.TestCase):
    def test_root_is_exact_10_5_1_release_tree(self):
        self.assertEqual(
            git_object("src/releases/10.5.1/drvAppleCMD646Root-104.2.2"),
            ROOT_TREE,
        )

    def test_controller_is_exact_historical_gitlink(self):
        self.assertEqual(git_object(HISTORICAL_PATH), CONTROLLER_COMMIT)

        config = configparser.ConfigParser()
        config.read(str(ROOT / ".gitmodules"))
        section = 'submodule "{}"'.format(HISTORICAL_PATH)
        self.assertTrue(config.has_section(section))
        self.assertEqual(config.get(section, "path"), HISTORICAL_PATH)
        self.assertEqual(
            config.get(section, "url"),
            "https://github.com/apple-oss-distributions/CMD646ATA.git",
        )

        lock = json.loads((ROOT / "historical/SOURCE_LOCK.json").read_text())
        entries = [x for x in lock["sources"] if x["path"] == HISTORICAL_PATH]
        self.assertEqual(len(entries), 1)
        entry = entries[0]
        self.assertEqual(entry["component"], "CMD646ATA")
        self.assertEqual(entry["tag"], "CMD646ATA-107.3.1")
        self.assertEqual(entry["commit"], CONTROLLER_COMMIT)

    def test_root_publishes_cmd646_device_nubs(self):
        header = (RELEASE_ROOT / "CMD646Root.h").read_text(encoding="latin-1")
        source = (RELEASE_ROOT / "CMD646Root.cpp").read_text(encoding="latin-1")
        project = (RELEASE_ROOT / "CMD646Root.pbproj/project.pbxproj").read_text(
            encoding="latin-1"
        )

        self.assertIn("class CMD646Root : public IOService", header)
        self.assertIn("class CMD646Device : public IOService", header)
        self.assertIn("nub = new CMD646Device", source)
        self.assertIn("IOPCIDevice", source)
        self.assertIn("CMD646Root.kext", project)

    def test_provenance_retains_controller_tree_identity(self):
        provenance = (
            ROOT / "docs/provenance/leopard-cmd646-ata-donors.md"
        ).read_text()
        self.assertIn(CONTROLLER_COMMIT, provenance)
        self.assertIn(CONTROLLER_TREE, provenance)
        self.assertIn(
            "historical/10.5/CMD646ATA/CMD646ATA-107.3.1",
            provenance,
        )


if __name__ == "__main__":
    unittest.main()
