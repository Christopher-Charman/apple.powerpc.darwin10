"""Static source audit for Apple's unchanged text_cmds-71 PowerPC tree."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "src/powerpc/text_cmds-71"
RR = ROOT / "src/releases/10.6.8/text_cmds-71"
TREE = "b7b42dae97abbb5021472fdc6abb38b800527090"
MANIFEST = ROOT / "patches/text_cmds-71-ppc-source-audit.json"
LEOPARD_68 = ["10.5.1", "10.5.2"]
LEOPARD_69 = [f"10.5.{n}" for n in range(3, 9)]
SNOW = ["10.6"] + [f"10.6.{n}" for n in range(1, 9)]
SUBPROJECTS = [
    "banner","cat","col","colrm","column","comm","csplit","cut","ed","expand",
    "fmt","fold","head","join","lam","look","nl","paste","pr","rev","rs","sed",
    "sort","split","tail","tr","ul","unexpand","uniq","unvis","vis","wc","md5",
]

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "text_cmds"]
    if len(matches) != 1:
        raise AssertionError("expected one text_cmds entry in " + version)
    return matches[0]["tag"]

class TextCmds71PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/text_cmds-71"), TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/text_cmds-71"), TREE)
        self.assertEqual(
            g("diff", "--name-only", "HEAD:src/releases/10.6.8/text_cmds-71",
              "HEAD:src/powerpc/text_cmds-71"),
            "",
        )

    def test_release_lineage(self):
        for version in LEOPARD_68:
            self.assertEqual(release_tag(version), "text_cmds-68", version)
        for version in LEOPARD_69:
            self.assertEqual(release_tag(version), "text_cmds-69", version)
        for version in SNOW:
            self.assertEqual(release_tag(version), "text_cmds-71", version)

    def test_all_built_subprojects_inherit_bsdcommon(self):
        top = (AR / "Makefile").read_text(encoding="latin-1")
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/BSDCommon.make", top)
        for sub in SUBPROJECTS:
            makefile = (AR / sub / "Makefile").read_text(encoding="latin-1")
            self.assertIn(
                "include $(MAKEFILEPATH)/CoreOS/ReleaseControl/BSDCommon.make",
                makefile,
                sub,
            )

    def test_bsdcommon_preserves_xbs_architecture_flags(self):
        bsd = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/BSDCommon.make").read_text(encoding="latin-1")
        common = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/Common.make", bsd)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)", common)
        self.assertIn('Environment += CFLAGS="$(CFLAGS)"', common)
        self.assertIn('Environment += LDFLAGS="$(LDFLAGS)"', common)
        self.assertIn('CMD="$(CC) $($(STYLE)_CFLAGS) -c', bsd)
        self.assertIn("$(CC) $(RELEASE_LDFLAGS) -o $(SYMROOT)/$(ProductName)", bsd)

    def test_sort_build_uses_powerpc_correct_big_endian_config(self):
        makefile = (AR / "sort/Makefile").read_text(encoding="latin-1")
        config = (AR / "sort/config.h").read_text(encoding="latin-1")
        self.assertIn("-DHAVE_CONFIG_H", makefile)
        self.assertIn("-I.", makefile)
        self.assertEqual(config.count("#define WORDS_BIGENDIAN 1"), 1)
        self.assertNotIn("#undef WORDS_BIGENDIAN", config)

    def test_no_darwin_intel_or_ppc_implementation_split(self):
        hits = []
        asm = []
        for path in AR.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix in (".s", ".S", ".asm"):
                asm.append(str(path.relative_to(AR)))
            if path.suffix not in (".c", ".h"):
                continue
            text = path.read_text(encoding="latin-1")
            for token in ("__ppc__", "__ppc64__", "__powerpc__", "__x86_64__"):
                if token in text:
                    hits.append((str(path.relative_to(AR)), token))
        self.assertEqual(hits, [])
        self.assertEqual(asm, [])
        system = (AR / "sort/system.h").read_text(encoding="latin-1")
        self.assertIn("defined _AIX && defined _I386", system)
        self.assertIn("AIX PS/2 counts st_blocks in 4K units", system)

    def test_manifest_records_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertEqual(m["release_tree_sha"], TREE)
        self.assertEqual(m["architecture_review"]["sort_words_bigendian"], 1)
        self.assertTrue(m["architecture_review"]["all_built_subprojects_use_bsdcommon"])

if __name__ == "__main__":
    unittest.main()
