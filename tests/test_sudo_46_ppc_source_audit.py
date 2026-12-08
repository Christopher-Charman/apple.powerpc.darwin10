"""Static source audit for sudo-46 PowerPC32 target/config correction."""
import difflib
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RR = ROOT / "src/releases/10.6.8/sudo-46"
AR = ROOT / "src/powerpc/sudo-46"
PROJECT = Path("sudo.xcodeproj/project.pbxproj")
CONFIG = Path("src/config.h")
PATCH = ROOT / "patches/sudo-46-ppc32-arch-config.patch"
MANIFEST = ROOT / "patches/sudo-46-ppc32-arch-config.json"

RELEASE_TREE = "1fe1d8854b9c767707d4a942c1c7a1ccb42388f5"
ACTIVE_TREE = "cd866e7a022c37f084e0f041ffa8a0b1d44b4c11"
RELEASE_PROJECT = "7fed83daf3ba2cedc53fd1ef84fcfcdb965889df"
ACTIVE_PROJECT = "c05b39af218910facb75cedadbbe28b414a49072"
RELEASE_CONFIG = "764a47142cea974db76e463a4586879f86a5361a"
ACTIVE_CONFIG = "505f3f806ab9bdf720292cbb160cedd8411d5417"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def block(source, marker):
    start = source.index(marker)
    end = source.index("\n\t\t};", start)
    return source[start:end]

class Sudo46PPCSourceAudit(unittest.TestCase):
    def test_pinned_tree_and_blob_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/sudo-46"), RELEASE_TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/sudo-46"), ACTIVE_TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/sudo-46/" + str(PROJECT)), RELEASE_PROJECT)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/sudo-46/" + str(PROJECT)), ACTIVE_PROJECT)
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/sudo-46/" + str(CONFIG)), RELEASE_CONFIG)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/sudo-46/" + str(CONFIG)), ACTIVE_CONFIG)
        changed = g("diff", "--name-only", "HEAD:src/releases/10.6.8/sudo-46", "HEAD:src/powerpc/sudo-46").splitlines()
        self.assertEqual(changed, ["src/config.h", "sudo.xcodeproj/project.pbxproj"])

    def test_exact_two_file_patch(self):
        parts = []
        for rel in (PROJECT, CONFIG):
            before = (RR / rel).read_text(encoding="latin-1")
            after = (AR / rel).read_text(encoding="latin-1")
            parts.extend(difflib.unified_diff(
                before.splitlines(keepends=True),
                after.splitlines(keepends=True),
                fromfile="a/src/powerpc/sudo-46/" + str(rel),
                tofile="b/src/powerpc/sudo-46/" + str(rel),
            ))
        self.assertEqual(PATCH.read_text(encoding="utf-8"), "".join(parts))

    def test_project_selects_ppc32_once_and_targets_inherit(self):
        project = (AR / PROJECT).read_text(encoding="latin-1")
        common = block(project, "\t\t1DEB928B08733DD80010E9CD /* Release */ = {")
        self.assertEqual(common.count("ARCHS = ppc;"), 2)
        self.assertEqual(common.count("VALID_ARCHS = ppc;"), 1)
        self.assertIn("\t\t\t\tARCHS = ppc;", common)
        self.assertIn("\t\t\t\tVALID_ARCHS = ppc;", common)
        for ident in ("1CE32BA20F42314800C2C6A0", "1DEB928708733DD80010E9CD"):
            target = block(project, "\t\t" + ident + " /* Release */ = {")
            self.assertNotIn("\tARCHS =", target)
            self.assertNotIn("VALID_ARCHS =", target)

    def test_checked_in_config_uses_ppc32_safe_quad_path(self):
        project = (AR / PROJECT).read_text(encoding="latin-1")
        config = (AR / CONFIG).read_text(encoding="latin-1")
        snprintf = (AR / "src/snprintf.c").read_text(encoding="latin-1")
        self.assertIn("path = src/config.h;", project)
        self.assertNotIn("config.status", project)
        self.assertNotIn("configure;", project)
        self.assertIn("#if defined(__LP64__)\n#define LONG_IS_QUAD 1\n#endif", config)
        self.assertIn("# ifdef LONG_IS_QUAD", snprintf)
        self.assertIn("__ultoa((unsigned long)(v)", snprintf)
        self.assertIn("unsigned long long val;", snprintf)

    def test_leopard_predecessor_is_ppc32_not_ppc64(self):
        plist = (ROOT / "tooling/darwinbuild/plists/9A581.plist").read_text(encoding="latin-1")
        self.assertIn('RC_ARCHS = "ppc i386";', "\n".join(plist.splitlines()[:25]))
        start = plist.index("\t\tsudo = {")
        end = plist.index("\n\t\t};", start)
        sudo = plist[start:end]
        self.assertIn("version = 28;", sudo)
        self.assertNotIn("RC_ARCHS", sudo)

    def test_manifest_records_narrow_acceptance(self):
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["release_tree_sha"], RELEASE_TREE)
        self.assertEqual(m["active_tree_sha"], ACTIVE_TREE)
        self.assertEqual(m["architecture_policy"]["selected"], ["ppc"])
        self.assertFalse(m["architecture_policy"]["ppc64_claim"])
        self.assertEqual(m["abi_fix"]["condition"], "__LP64__")

if __name__ == "__main__":
    unittest.main()
