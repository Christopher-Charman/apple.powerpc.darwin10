"""Static frontier audit for the cumulative smb-431.11 PowerPC source state."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/smb-431.11"
RR = "src/releases/10.6.8/smb-431.11"
PROJECT = "smb.xcodeproj/project.pbxproj"
AUDIT = ROOT / "patches/smb-431.11-ppc-source-audit.json"
LEGACY = ROOT / "patches/smb-431.11-libsmb-ppc64.json"

RELEASE_TREE = "4c8663dbb19ef7afb891e6fb5b141e8749a01fbc"
ACTIVE_TREE = "4cf7b0450db2064001a1357224142ee681833af2"
RELEASE_PROJECT = "436f4c13948cd6c42f8fb191d6c870ad82219c2e"
ACTIVE_PROJECT = "733e0d7751917674eea63df11a7d51eb0b645b4c"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

class SMB43111PPCSourceAudit(unittest.TestCase):
    def test_canonical_tree_and_blob_pins(self):
        self.assertEqual(g("rev-parse", "HEAD:" + RR), RELEASE_TREE)
        self.assertEqual(g("rev-parse", "HEAD:" + AR), ACTIVE_TREE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR + "/" + PROJECT), RELEASE_PROJECT)
        self.assertEqual(g("rev-parse", "HEAD:" + AR + "/" + PROJECT), ACTIVE_PROJECT)

    def test_only_project_metadata_differs_from_pristine(self):
        self.assertEqual(
            g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR),
            PROJECT,
        )

    def test_exact_cumulative_valid_arch_delta(self):
        release = (ROOT / RR / PROJECT).read_text(encoding="latin-1").splitlines()
        active = (ROOT / AR / PROJECT).read_text(encoding="latin-1").splitlines()
        self.assertEqual(len(release), len(active))
        changed = [(a, b) for a, b in zip(release, active) if a != b]
        self.assertEqual(len(changed), 18)

        ppc32 = (
            'VALID_ARCHS = "i386 x86_64";',
            'VALID_ARCHS = "ppc i386 x86_64";',
        )
        ppc64 = (
            'VALID_ARCHS = "i386 ppc x86_64";',
            'VALID_ARCHS = "i386 ppc ppc64 x86_64";',
        )
        self.assertEqual(sum(ppc32[0] in a and ppc32[1] in b for a, b in changed), 16)
        self.assertEqual(sum(ppc64[0] in a and ppc64[1] in b for a, b in changed), 2)

    def test_audit_and_existing_lineage_manifest_agree(self):
        audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        legacy = json.loads(LEGACY.read_text(encoding="utf-8"))
        self.assertEqual(audit["release_tree_sha"], RELEASE_TREE)
        self.assertEqual(audit["active_tree_sha"], ACTIVE_TREE)
        self.assertEqual(audit["project_delta"]["total_changed_lines"], 18)
        self.assertEqual(audit["project_delta"]["ppc32_valid_arch_changes"], 16)
        self.assertEqual(audit["project_delta"]["libsmb_ppc64_valid_arch_changes"], 2)
        self.assertFalse(audit["implementation_source_mutation"])
        self.assertEqual(
            audit["project_delta"]["ppc64_config_ids"],
            legacy["ppc64_scope"],
        )
        self.assertEqual(legacy["reviewer"], "independent source review accepted 2026-12-08")

if __name__ == "__main__":
    unittest.main()
