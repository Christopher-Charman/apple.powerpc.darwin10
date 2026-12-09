"""Source-only regression for vim-44 PowerPC Xcode architecture restoration."""
import difflib
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/vim-44"
RR = "src/releases/10.6.8/vim-44"
TREE_ACTIVE = "79bb7a2029fb00df38b2e7ba3c1927447fc234f2"
TREE_RELEASE = "fbd5eeb97f1b1d6cf5790755d5cab0474330ef55"
LEAF = "vim.xcodeproj/project.pbxproj"
PROJECT_ACTIVE = "802a2cf7418aae6f99abc57cb73b6e9ebc6d933e"
PROJECT_RELEASE = "98b0610879e36e811dd31cfa59c9d93214d537a1"
OLD = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
NEW = "\t\t\t\tARCHS = ppc;"
PATCH = ROOT / "patches/vim-44-ppc-xcode-arch.patch"
MANIFEST = ROOT / "patches/vim-44-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "vim"]
    if len(matches) != 1:
        raise AssertionError("expected one vim entry in " + version)
    return matches[0]["tag"]

class Vim44PPCSourceAudit(unittest.TestCase):
    def test_exact_release_delta_and_patch(self):
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE_ACTIVE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE_RELEASE)
        self.assertEqual(g("rev-parse", "HEAD:" + AR + "/" + LEAF), PROJECT_ACTIVE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR + "/" + LEAF), PROJECT_RELEASE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), LEAF)

        pristine = (ROOT / RR / LEAF).read_text()
        active = (ROOT / AR / LEAF).read_text()
        self.assertEqual(pristine.count(OLD), 1)
        self.assertEqual(active, pristine.replace(OLD, NEW))
        expected = "".join(difflib.unified_diff(
            pristine.splitlines(keepends=True),
            active.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + AR.split("/", 2)[-1] + "/" + LEAF,
            tofile="b/src/powerpc/" + AR.split("/", 2)[-1] + "/" + LEAF,
        ))
        self.assertEqual(PATCH.read_text(), expected)

    def test_project_selector_reaches_both_native_targets(self):
        active = (ROOT / AR / LEAF).read_text()
        self.assertEqual(active.count(NEW), 1)
        self.assertNotIn("ARCHS_STANDARD_32_64_BIT", active)
        self.assertEqual(active.count("ARCHS = "), 1)
        self.assertIn('Build configuration list for PBXNativeTarget "vim"', active)
        self.assertIn('Build configuration list for PBXNativeTarget "xxd"', active)
        self.assertNotIn('ARCHS = "$(NATIVE_ARCH)"', active)

    def test_upstream_build_system_retains_powerpc_support(self):
        configure = (ROOT / AR / "src/configure.in").read_text(encoding="latin-1")
        aap = (ROOT / AR / "src/main.aap").read_text(encoding="latin-1")
        install = (ROOT / AR / "src/INSTALLmac.txt").read_text(encoding="latin-1")
        self.assertIn("--with-mac-arch=ARCH", configure)
        self.assertIn('MACARCH="ppc"', configure)
        self.assertIn('CPPFLAGS="$CPPFLAGS -arch ppc"', configure)
        self.assertIn('LDFLAGS="$LDFLAGS -arch ppc"', configure)
        self.assertIn('-arch i386 -arch ppc', configure)
        self.assertIn('arch = "ppc"', aap)
        self.assertIn('--with-mac-arch=$arch', aap)
        self.assertIn('./configure --with-mac-arch=ppc', install)

    def test_generated_intel_records_are_not_xcode_architecture_authority(self):
        project = (ROOT / AR / LEAF).read_text()
        config_mk = (ROOT / AR / "src/auto/config.mk").read_text(encoding="latin-1")
        cache = (ROOT / AR / "src/auto/config.cache").read_text(encoding="latin-1")
        pathdef = (ROOT / AR / "src/auto/pathdef.c").read_text(encoding="latin-1")
        config_h = (ROOT / AR / "src/auto/config.h").read_text(encoding="latin-1")

        self.assertIn("-arch i386 -arch x86_64", config_mk)
        self.assertIn("-arch i386 -arch x86_64", cache)
        self.assertIn("-arch armv7 -arch i386 -arch x86_64", pathdef)
        self.assertIn("pathdef.c in Sources", project)
        self.assertNotIn("config.mk in Sources", project)
        self.assertNotIn("config.cache in Sources", project)

        for token in ("WORDS_BIGENDIAN", "SIZEOF_LONG", "SIZEOF_VOID_P",
                      "__i386__", "__x86_64__", "__ppc__", "__ppc64__"):
            self.assertNotIn(token, config_h)
        self.assertIn("#define SIZEOF_INT 4", config_h)

    def test_release_lineage(self):
        self.assertEqual(release_tag("10.5.8"), "vim-39")
        for version in ("10.6","10.6.1","10.6.2"):
            self.assertEqual(release_tag(version), "vim-43", version)
        for version in ("10.6.3","10.6.4","10.6.5","10.6.6","10.6.7","10.6.8"):
            self.assertEqual(release_tag(version), "vim-44", version)

    def test_manifest_pins_source_correction(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["active_tree_sha"], TREE_ACTIVE)
        self.assertEqual(m["pristine_tree_sha"], TREE_RELEASE)
        self.assertEqual(m["changed_leaf_paths"], [LEAF])
        self.assertEqual(m["architecture_review"]["project_arch_selector_after"], "ppc")
        self.assertFalse(m["architecture_review"]["generated_config_mk_is_architecture_authority"])

if __name__ == "__main__":
    unittest.main()
