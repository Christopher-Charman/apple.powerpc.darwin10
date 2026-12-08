"""Static source audit for Apple's unchanged shell_cmds-149 PowerPC path."""
import json,subprocess,unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/shell_cmds-149"
RR="src/releases/10.6.8/shell_cmds-149"
TREE="1b779ff4326820080ae694e1b5a900d8ff750fca"
MANIFEST=ROOT/"patches/shell_cmds-149-ppc-source-audit.json"

def g(*a):
    return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class ShellCmds149PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_suite_inherits_bsdcommon_architecture_policy(self):
        top=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        bsd=(ROOT/"src/powerpc/CoreOSMakefiles-63/ReleaseControl/BSDCommon.make").read_text(encoding="latin-1")
        common=(ROOT/"src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        implicit=(ROOT/"src/powerpc/CoreOSMakefiles-63/Standard/Implicit.make").read_text(encoding="latin-1")
        self.assertIn("CoreOS/ReleaseControl/BSDCommon.make",top)
        self.assertNotIn("ARCHS =",top)
        self.assertNotIn("VALID_ARCHS",top)
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/Common.make",bsd)
        self.assertIn('make recurse TARGET=$@ RC_ARCHS="$(RC_ARCHS)"',bsd)
        self.assertIn("RELEASE_CFLAGS = $(CFLAGS)",bsd)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)",common)
        self.assertIn("CFLAGS   = $(CC_Flags)",implicit)

    def test_uname_explicitly_reports_powerpc_for_both_ppc_modes(self):
        s=(ROOT/AR/"uname/uname.c").read_text(encoding="latin-1")
        self.assertIn("#if defined(__ppc__) || defined(__ppc64__)",s)
        self.assertIn('fputs("powerpc", stdout);',s)
        self.assertIn("#elif defined (__i386__) || defined(__x86_64__)",s)
        self.assertIn("#elif defined(__arm__)",s)

    def test_reviewed_subprojects_keep_shared_build_policy(self):
        for sub in ("uname","machine"):
            s=(ROOT/AR/sub/"Makefile").read_text(encoding="latin-1")
            self.assertIn("CoreOS/ReleaseControl/BSDCommon.make",s)
            self.assertNotIn("ARCHS =",s)
            self.assertNotIn("VALID_ARCHS",s)
        machine=(ROOT/AR/"machine/machine.c").read_text(encoding="latin-1")
        self.assertIn("puts(MACHINE);",machine)

    def test_pinned_blobs_and_manifest(self):
        expected={
          "Makefile":"0afb832051b6514c1d1fe859c0be4344d213095f",
          "uname/Makefile":"ac34c9a92200d95abb1fd28bef8578b968356bf4",
          "uname/uname.c":"ddca5fdb8412f54d54c1a665e3421bcf4132fb81",
          "machine/Makefile":"ef477ec32b6773b6e8dd4b041d25b75829610a33",
          "machine/machine.c":"687eecce9a847057f91322436d3abef414ca2dba"
        }
        for p,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),sha,p)
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["snow_release_tag_invariant"],"shell_cmds-149")
        self.assertTrue(m["architecture_review"]["bsdcommon_recurse_rc_archs"])
        self.assertEqual(m["architecture_review"]["uname_ppc32_ppc64_reporting"],"powerpc")
        self.assertFalse(m["architecture_review"]["intel_only_source_selector"])

if __name__=="__main__":
    unittest.main()
