"""Static source audit for Apple's unchanged tcsh-63.2 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "src/powerpc/tcsh-63.2"
RR = ROOT / "src/releases/10.6.8/tcsh-63.2"
TREE = "398cebc2b41efbb58e4eae0e902f75b38b5731cd"
MANIFEST = ROOT / "patches/tcsh-63.2-ppc-source-audit.json"

LEOPARD = [f"10.5.{n}" for n in range(1, 9)]
SNOW_OLD = ["10.6", "10.6.1", "10.6.2"]
SNOW_FINAL = ["10.6.3", "10.6.4", "10.6.5", "10.6.6", "10.6.7", "10.6.8"]

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "tcsh"]
    if len(matches) != 1:
        raise AssertionError("expected one tcsh entry in " + version)
    return matches[0]["tag"]

class Tcsh632PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/tcsh-63.2"), TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/tcsh-63.2"), TREE)
        self.assertEqual(
            g("diff", "--name-only", "HEAD:src/releases/10.6.8/tcsh-63.2",
              "HEAD:src/powerpc/tcsh-63.2"),
            "",
        )

    def test_release_lineage(self):
        for version in LEOPARD:
            self.assertEqual(release_tag(version), "tcsh-60", version)
        for version in SNOW_OLD:
            self.assertEqual(release_tag(version), "tcsh-63.1", version)
        for version in SNOW_FINAL:
            self.assertEqual(release_tag(version), "tcsh-63.2", version)

    def test_xbs_architecture_flags_reach_configure_and_make(self):
        top = (AR / "Makefile").read_text(encoding="latin-1")
        gnu = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/GNUSource.make").read_text(encoding="latin-1")
        common = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        implicit = (ROOT / "src/powerpc/CoreOSMakefiles-63/Standard/Implicit.make").read_text(encoding="latin-1")
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/GNUSource.make", top)
        self.assertIn("include $(CoreOSMakefiles)/ReleaseControl/Common.make", gnu)
        self.assertIn("$(Environment) $(Extra_Configure_Environment)", gnu)
        self.assertIn("Extra_Make_Flags ?= $(Environment)", gnu)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)", common)
        self.assertIn('Environment += CFLAGS="$(CFLAGS)"', common)
        self.assertIn('Environment += LDFLAGS="$(LDFLAGS)"', common)
        self.assertIn("CC_Flags  = $(CC_Archs)", implicit)
        self.assertIn("LD_Flags  = $(CC_Archs)", implicit)
        self.assertNotIn("-arch i386", top)
        self.assertNotIn("-arch x86_64", top)

    def test_apple_osx_host_table_retains_powerpc(self):
        patch = (AR / "patches/host.defs.patch").read_text(encoding="latin-1")
        host = (AR / "tcsh/host.defs").read_text(encoding="latin-1")
        self.assertIn("hosttype: defined(__ppc__)", patch)
        self.assertIn("machtype: defined(__ppc__)", patch)
        self.assertIn("hosttype: defined(__ppc__)", host)
        self.assertIn(': "powermac"', host)
        self.assertIn("machtype: defined(__ppc__)", host)
        self.assertIn(': "powerpc"', host)

    def test_autoconf_and_wait_paths_are_not_intel_only(self):
        guess = (AR / "tcsh/config.guess").read_text(encoding="latin-1")
        sub = (AR / "tcsh/config.sub").read_text(encoding="latin-1")
        wait = (AR / "tcsh/tc.wait.h").read_text(encoding="latin-1")
        self.assertIn("*:Darwin:*:*)", guess)
        self.assertIn("echo `uname -p`-apple-darwin${UNAME_RELEASE}", guess)
        self.assertIn("| powerpc | powerpc64 |", sub)
        self.assertIn("ppc64)", sub)
        self.assertIn("This wait is for big-endians and little endians", wait)
        self.assertIn("defined(__i386__)", wait)

    def test_manifest_records_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertEqual(m["release_tree_sha"], TREE)
        self.assertTrue(m["architecture_review"]["apple_host_defs_retains_ppc"])
        self.assertTrue(m["architecture_review"]["xbs_rc_archs_reach_configure_and_make"])

if __name__ == "__main__":
    unittest.main()
