"""Static source audit for Apple's unchanged srm-6 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/srm-6"
RR = "src/releases/10.6.8/srm-6"
TREE = "4a525f3beaf4a4d74cb857e9276ddaf79d48608b"
MANIFEST = ROOT / "patches/srm-6-ppc-source-audit.json"

LEOPARD = [f"10.5.{n}" for n in range(1, 9)]
SNOW = ["10.6"] + [f"10.6.{n}" for n in range(1, 9)]

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    entries = [p for p in data["projects"] if p["project"] == "srm"]
    if len(entries) != 1:
        raise AssertionError("expected one srm entry in " + version)
    return entries[0]["tag"]

class SRM6PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE)
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), "")

    def test_ppc_leopard_and_snow_manifests_keep_srm_6(self):
        for version in LEOPARD + SNOW:
            self.assertEqual(release_tag(version), "srm-6", version)

    def test_gnusource_propagates_rc_archs(self):
        top = (ROOT / AR / "Makefile").read_text(encoding="latin-1")
        gnu = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/GNUSource.make").read_text(encoding="latin-1")
        common = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        implicit = (ROOT / "src/powerpc/CoreOSMakefiles-63/Standard/Implicit.make").read_text(encoding="latin-1")
        self.assertIn("CoreOS/ReleaseControl/GNUSource.make", top)
        self.assertNotIn("VALID_ARCHS", top)
        self.assertNotIn("ARCHS =", top)
        self.assertIn("include $(CoreOSMakefiles)/ReleaseControl/Common.make", gnu)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)", common)
        self.assertIn("CC_Flags  = $(CC_Archs)", implicit)
        self.assertIn("CFLAGS   = $(CC_Flags)", implicit)

    def test_implementation_has_no_cpu_or_endian_selector(self):
        roots = [ROOT / AR / "srm/src", ROOT / AR / "srm/lib"]
        forbidden = (
            "__i386__", "__x86_64__", "__ppc__", "__ppc64__",
            "__LITTLE_ENDIAN__", "__BIG_ENDIAN__", "__BYTE_ORDER",
            "__DARWIN_BYTE_ORDER",
        )
        for base in roots:
            for path in base.iterdir():
                if path.suffix not in (".c", ".h"):
                    continue
                text = path.read_text(encoding="latin-1")
                for token in forbidden:
                    self.assertNotIn(token, text, str(path.relative_to(ROOT)))

    def test_empty_file_verbose_fix_is_arch_neutral(self):
        source = (ROOT / AR / "srm/src/sunlink.c").read_text(encoding="latin-1")
        fn = source[source.index("void update_progress"):source.index("unsigned char *align_buffer")]
        self.assertIn("if (!bytes_total)", fn)
        self.assertIn("return;", fn)
        self.assertLess(fn.index("if (!bytes_total)"), fn.index("/bytes_total"))
        self.assertNotIn("#if", fn)
        plist = (ROOT / AR / "srm.plist").read_text(encoding="latin-1")
        self.assertIn("divide by 0", plist)
        self.assertIn("Intel only", plist)

    def test_pinned_manifest(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertEqual(m["release_tree_sha"], TREE)
        self.assertTrue(m["architecture_review"]["rc_archs_become_compiler_arch_flags"])
        self.assertFalse(m["architecture_review"]["implementation_cpu_selectors"])
        self.assertTrue(m["architecture_review"]["empty_file_verbose_divide_guard_arch_neutral"])

if __name__ == "__main__":
    unittest.main()
