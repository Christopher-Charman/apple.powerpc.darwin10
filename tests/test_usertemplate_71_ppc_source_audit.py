"""Static source audit for Apple's unchanged usertemplate-71 payload."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/usertemplate-71"
RR = "src/releases/10.6.8/usertemplate-71"
TREE = "691c0322371442f6a458d9a10c218ca5761a1633"
MANIFEST = ROOT / "patches/usertemplate-71-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "usertemplate"]
    if len(matches) != 1:
        raise AssertionError("expected one usertemplate entry in " + version)
    return matches[0]["tag"]

class Usertemplate71PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), "")
        entries = g("ls-tree", "-r", "-t", "HEAD:" + AR).splitlines()
        blobs = g("ls-tree", "-r", "HEAD:" + AR).splitlines()
        self.assertEqual(len(entries), 52)
        self.assertEqual(len(blobs), 30)

    def test_payload_has_no_native_source(self):
        names = [line.split("\t", 1)[1] for line in g("ls-tree", "-r", "--name-only", "HEAD:" + AR).splitlines()]
        native = (".c", ".cc", ".cpp", ".cxx", ".m", ".mm", ".s", ".S", ".asm")
        self.assertFalse([name for name in names if name.endswith(native)])

    def test_makefile_is_install_only_and_architecture_neutral(self):
        make = (ROOT / AR / "makefile").read_text(encoding="latin-1")
        self.assertIn("include $(MAKEFILEPATH)/pb_makefiles/platform.make", make)
        self.assertIn('ditto "$(SRCROOT)" $(DESTINATION)', make)
        self.assertIn("/Developer/Tools/SetFile -a E", make)
        self.assertNotIn("$(CC)", make)
        self.assertNotIn("CFLAGS", make)
        self.assertNotIn("LDFLAGS", make)
        self.assertNotIn("ARCHS", make)
        self.assertNotIn("xcodebuild", make)

    def test_release_lineage(self):
        self.assertEqual(release_tag("10.5.8"), "usertemplate-66")
        for version in ("10.6","10.6.1","10.6.2","10.6.3","10.6.4","10.6.5","10.6.6","10.6.7","10.6.8"):
            self.assertEqual(release_tag(version), "usertemplate-71", version)

    def test_manifest_records_unchanged_install_payload(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertEqual(m["release_tree_sha"], TREE)
        self.assertEqual(m["architecture_review"]["native_source_files"], 0)
        self.assertTrue(m["architecture_review"]["install_only_payload"])

if __name__ == "__main__":
    unittest.main()
