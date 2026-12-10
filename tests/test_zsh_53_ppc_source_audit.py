"""Source-only audit for the zsh-53 PPC32 configure architecture policy."""
import hashlib
import json
import plistlib
import re
import subprocess
import tarfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/zsh-53"
RR = "src/releases/10.6.8/zsh-53"
TREE_ACTIVE = "68674dd9924d87afb0429eff5babf6fa07d5f23e"
TREE_RELEASE = "b8e07e488ab78708a41886e2ac896474955b2c5f"
LEAF = "Makefile"
ACTIVE_MAKE = "dcbbea5d6bf14caa2c1ab8890bb361440fc6c194"
RELEASE_MAKE = "c8eae8a193b5f4853e23dec65adedcf23da076ef"
POLICY = "override RC_ARCHS := ppc i386"
MANIFEST = ROOT / "patches/zsh-53-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "zsh"]
    if len(matches) != 1:
        raise AssertionError("expected one zsh entry in " + version)
    return matches[0]["tag"]

def project_block(text, name):
    m = re.search(r"\n\t\t" + re.escape(name) + r" = \{(.*?)\n\t\t\};", text, re.S)
    if not m:
        raise AssertionError("missing project block: " + name)
    return m.group(1)

class Zsh53PPCSourceAudit(unittest.TestCase):
    def test_exact_single_leaf_delta(self):
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE_ACTIVE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE_RELEASE)
        self.assertEqual(g("rev-parse", "HEAD:" + AR + "/" + LEAF), ACTIVE_MAKE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR + "/" + LEAF), RELEASE_MAKE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), LEAF)
        self.assertEqual(len(g("ls-tree", "-r", "-t", "HEAD:" + AR).splitlines()), 1319)
        self.assertEqual(len(g("ls-tree", "-r", "HEAD:" + AR).splitlines()), 1250)

    def test_makefile_adds_only_the_abi_consistent_arch_policy(self):
        pristine = (ROOT / RR / "Makefile").read_text()
        active = (ROOT / AR / "Makefile").read_text()
        anchor = "# It's a GNU Source project\n"
        insertion = (
            "# Keep configure-generated ABI results consistent across the universal build.\n"
            "# Leopard's shipped zsh used the same-width ppc/i386 pair; Snow's mixed\n"
            "# i386/x86_64 pair shares one config.h and is not a safe template for PPC64.\n"
            "override RC_ARCHS := ppc i386\n\n"
        )
        self.assertEqual(active, pristine.replace(anchor, insertion + anchor, 1))
        self.assertEqual(active.count(POLICY), 1)
        self.assertLess(active.index(POLICY), active.index("GNUSource.make"))

    def test_coreos_wrapper_configures_once_with_all_arch_flags(self):
        common = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text()
        implicit = (ROOT / "src/powerpc/CoreOSMakefiles-63/Standard/Implicit.make").read_text()
        gnu = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/GNUSource.make").read_text()

        self.assertIn("BuildDirectory = $(OBJROOT)", common)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)", common)
        self.assertIn('Environment += CFLAGS="$(CFLAGS)"', common)
        self.assertIn("CC_Flags  = $(CC_Archs)", implicit)
        self.assertIn("CFLAGS   = $(CC_Flags)", implicit)
        self.assertIn("ConfigStamp = $(BuildDirectory)/configure-stamp", gnu)
        self.assertEqual(gnu.count("cd $(BuildDirectory) && $(Environment)"), 1)
        self.assertNotIn("$(foreach ARCH", gnu)

    def test_zsh_configure_has_shared_abi_width_results_consumed_by_source(self):
        configure = (ROOT / RR / "zsh/configure.ac").read_text()
        self.assertIn("sizeof(long) < 8", configure)
        self.assertIn("AC_DEFINE(LONG_IS_64_BIT)", configure)
        self.assertIn("sizeof(off_t) < 8", configure)
        self.assertIn("AC_DEFINE(OFF_T_IS_64_BIT)", configure)
        self.assertIn("sizeof(ino_t) < 8", configure)
        self.assertIn("AC_DEFINE(INO_T_IS_64_BIT)", configure)
        self.assertIn("RLIM_T_IS_LONG_LONG", configure)

        zsh_h = (ROOT / RR / "zsh/Src/zsh.h").read_text()
        glob_c = (ROOT / RR / "zsh/Src/glob.c").read_text()
        self.assertIn("#ifndef LONG_IS_64_BIT", zsh_h)
        self.assertIn("# define PAD_64_BIT 1", zsh_h)
        self.assertIn("defined(OFF_T_IS_64_BIT)", glob_c)
        self.assertIn("defined(LONG_IS_64_BIT)", glob_c)

        config_in = (ROOT / RR / "zsh/config.h.in").read_text()
        for token in ("WORDS_BIGENDIAN", "AC_C_BIGENDIAN"):
            self.assertNotIn(token, configure)
            self.assertNotIn(token, config_in)

    def test_leopard_and_snow_build_records_bound_the_architecture_choice(self):
        leopard = (ROOT / "tooling/darwinbuild/plists/9A581.plist").read_text()
        snow = (ROOT / "tooling/darwinbuild/plists/10A432.plist").read_text()

        self.assertIn('RC_ARCHS = "ppc i386";', leopard)
        lz = project_block(leopard, "zsh")
        self.assertIn("version = 48;", lz)
        self.assertNotIn("RC_ARCHS", lz)

        self.assertIn('RC_ARCHS = "i386 x86_64";', snow)
        sz = project_block(snow, "zsh")
        self.assertIn("version = 53;", sz)
        self.assertNotIn("RC_ARCHS", sz)

    def test_published_archive_patch_boundary_and_lineage_remain_pinned(self):
        archive = ROOT / AR / "zsh-4.3.9.tar.bz2"
        self.assertEqual(
            g("rev-parse", "HEAD:" + AR + "/zsh-4.3.9.tar.bz2"),
            "7a647275f908c310948e2076cbf910e536f49ce2",
        )
        self.assertEqual(
            hashlib.sha1(archive.read_bytes()).hexdigest(),
            "7c80e1ad6b311ee5877172a1a7e0161a9a60da70",
        )
        plist = plistlib.loads((ROOT / AR / "zsh.plist").read_bytes())
        self.assertEqual(plist["OpenSourceVersion"], "4.3.9")
        self.assertEqual(plist["OpenSourceSHA1"], "7c80e1ad6b311ee5877172a1a7e0161a9a60da70")
        with tarfile.open(archive, "r:bz2") as tf:
            names = set(tf.getnames())
        self.assertIn("zsh-4.3.9/config.guess", names)
        self.assertIn("zsh-4.3.9/config.sub", names)

        for n in range(1, 9):
            self.assertEqual(release_tag(f"10.5.{n}"), "zsh-48")
        self.assertEqual(release_tag("10.6"), "zsh-53")
        for n in range(1, 9):
            self.assertEqual(release_tag(f"10.6.{n}"), "zsh-53")

        patch_names = [
            "utmpx_ut_user.patch","no_strip.patch","arg_zero.patch","zsh-Doc.patch",
            "svn-zsh-complete.patch","configure-traditional-cpp.patch","utils.c.patch",
            "PR-6370391.patch","config.h.ed",
        ]
        forbidden = ("__i386__", "__x86_64__", "__ppc__", "__ppc64__", "ARCHS =")
        for name in patch_names:
            data = (ROOT / AR / "patches" / name).read_text(errors="replace")
            for token in forbidden:
                self.assertNotIn(token, data, name + " contains " + token)

    def test_manifest_records_ppc32_not_ppc64_acceptance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertIn("override RC_ARCHS := ppc i386", m["mutation"])
        self.assertEqual(m["architecture_review"]["final_arch_pair"], "ppc i386")
        self.assertFalse(m["architecture_review"]["ppc64_product_claimed"])
        self.assertTrue(m["architecture_review"]["gnusource_single_configure_directory"])
        self.assertTrue(m["architecture_review"]["zsh_configure_has_runtime_width_probes"])

if __name__ == "__main__":
    unittest.main()
