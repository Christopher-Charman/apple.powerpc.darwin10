"""Guard bsdmanpages multi-owner Snow consolidation."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN = "c62819a460dcc7906465c4c213a7fc0211148960"
MANIFEST = ROOT / "patches/bsdmanpages-superproject-consolidation.json"

def git(*args):
    return subprocess.check_output(["git", *args], cwd=str(ROOT), text=True).strip()

class BsdManpagesConsolidationTests(unittest.TestCase):
    def test_superproject_pin_is_exact(self):
        self.assertEqual(git("rev-parse", "HEAD:src/apple-darwin-10.6.8/bsdmanpages"), PIN)

    def test_not_a_tracked_release_manifest_member(self):
        for name in ("10.5.8.json", "10.6.json", "10.6.8.json"):
            data = json.loads((ROOT / "source-releases" / name).read_text())
            self.assertNotIn("bsdmanpages", {p["project"] for p in data["projects"]})

    def test_current_owner_witnesses_exist(self):
        paths = (
            "src/powerpc/xnu-1504.15.3/bsd/man/man3/queue.3",
            "src/powerpc/xnu-1504.15.3/bsd/man/man8/sticky.8",
            "src/powerpc/Libc-594.9.5/man/assert.3",
            "src/powerpc/Libc-594.9.5/man/environ.7",
            "src/powerpc/Libinfo-330.10/rpc.subproj/bindresvport.3",
            "src/powerpc/remote_cmds-22.1/rpcinfo.tproj/rpcinfo.8",
            "src/powerpc/system_cmds-498.2/accton.tproj/accton.8",
            "src/powerpc/bootp-198.2/bootpd.tproj/bootptab.5",
        )
        for path in paths:
            self.assertTrue((ROOT / path).is_file(), path)

    def test_forkpty_alias_is_owned_by_current_libc(self):
        text = (ROOT / "src/powerpc/Libc-594.9.5/util/Makefile.inc").read_text()
        self.assertIn("MLINKS += openpty.3 forkpty.3", text)
        self.assertIn("MLINKS += openpty.3 login_tty.3", text)

    def test_no_duplicate_historical_component_is_promoted(self):
        self.assertFalse((ROOT / "src/powerpc/bsdmanpages").exists())
        self.assertFalse(any((ROOT / "src/powerpc").glob("bsdmanpages-*")))

    def test_manifest_records_multi_owner_resolution(self):
        data = json.loads(MANIFEST.read_text())
        self.assertEqual(data["superproject_tree"], PIN)
        self.assertEqual(data["historical_blob_count"], 77)
        self.assertEqual(data["resolution"], "consolidated_into_current_snow_source_owners")
        self.assertEqual(data["acceptance"]["new_active_components"], 0)

if __name__ == "__main__":
    unittest.main()
