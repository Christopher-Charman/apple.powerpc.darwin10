"""Static source audit for Apple's unchanged xar-36.2 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/xar-36.2"
RR = "src/releases/10.6.8/xar-36.2"
TREE = "5a95e24dbb522c8845278f9d393a232a2861c780"
MANIFEST = ROOT / "patches/xar-36.2-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "xar"]
    if len(matches) != 1:
        raise AssertionError("expected one xar entry in " + version)
    return matches[0]["tag"]

class Xar362PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), "")
        self.assertEqual(len(g("ls-tree", "-r", "HEAD:" + AR).splitlines()), 99)

    def test_pinned_architecture_sensitive_blobs(self):
        expected = {
            "xar.xcodeproj/project.pbxproj": "69fa02053ce0845c7f825dfca06b125be3c85a7e",
            "xar/lib/lzmaxar.c": "ef68c6647a51968489c33c71d04a52433085ad2d",
            "xar/lib/macho.c": "bfa1157057f86a2a759bc702e591924c0a461783",
            "xar/lib/util.c": "bf3e2e8816dcdd94d35dbf87a526e73a60bd6ba1",
            "xar/lib/b64.c": "64a9882fb144fbd556da031dee50599c6e822b3d",
            "xar/lib/b64.h": "2caba99cfb9963464d0708df80c755d7e679a7dd",
            "xar/lib/signature.c": "d08240bf9f72505697ef871c0dd95b7a815b6ae0",
        }
        for path, sha in expected.items():
            self.assertEqual(g("rev-parse", "HEAD:" + AR + "/" + path), sha, path)

    def test_release_lineage(self):
        expected = {}
        expected.update({f"10.5.{n}": "xar-28" for n in range(1, 5)})
        expected.update({f"10.5.{n}": "xar-30" for n in range(5, 9)})
        expected.update({"10.6": "xar-36"})
        expected.update({f"10.6.{n}": "xar-36" for n in range(1, 4)})
        expected["10.6.4"] = "xar-36.1"
        expected.update({f"10.6.{n}": "xar-36.2" for n in range(5, 9)})
        for version, tag in expected.items():
            self.assertEqual(release_tag(version), tag, version)

    def test_snow_project_retains_ppc32_product(self):
        project = (ROOT / AR / "xar.xcodeproj/project.pbxproj").read_text()
        arch = 'ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc";'
        self.assertEqual(project.count(arch), 2)
        self.assertEqual(project.count('ARCHS = "$(ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1)";'), 2)
        self.assertNotIn('ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386";', project)
        self.assertIn("GCC_MODEL_TUNING = G5;", project)

    def test_ppc_filters_and_macho_metadata_are_preserved(self):
        lzma = (ROOT / AR / "xar/lib/lzmaxar.c").read_text()
        self.assertIn("#if defined (__ppc__) || defined (powerpc) || defined (__ppc64__)", lzma)
        self.assertIn("LZMA_FILTER_POWERPC", lzma)
        self.assertIn("LZMA_FILTER_X86", lzma)

        macho = (ROOT / AR / "xar/lib/macho.c").read_text()
        self.assertIn("#define PPC   0x00000012", macho)
        self.assertIn('case PPC: cpustr = "ppc"; break;', macho)
        self.assertIn('case PPC|BIT64: cpustr = "ppc64"; break;', macho)
        self.assertIn("xar_swap32(fh->magic)", macho)
        self.assertIn("xar_swap32(mh->cputype)", macho)

    def test_archive_endian_and_width_paths_are_host_safe(self):
        util = (ROOT / AR / "xar/lib/util.c").read_text()
        self.assertIn("if( ntohl(t) == t )", util)
        self.assertIn("out.i32[1] = ntohl(in->i32[0]);", util)
        self.assertIn("out.i32[0] = ntohl(in->i32[1]);", util)

        b64h = (ROOT / AR / "xar/lib/b64.h").read_text()
        sig = (ROOT / AR / "xar/lib/signature.c").read_text()
        self.assertIn("xar_to_base64(const unsigned char* input, size_t len)", b64h)
        self.assertIn("xar_from_base64(const unsigned char* input, size_t inputLength, size_t *outputLength)", b64h)
        self.assertIn("size_t outputLength = 0;", sig)

    def test_manifest_records_bounded_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["apple_tag"]["tree_sha"], TREE)
        self.assertEqual(m["historical_ppc_boundary"]["valid_archs"], ["ppc", "i386"])
        self.assertEqual(m["snow_project_architectures"], ["x86_64", "i386", "ppc"])
        self.assertTrue(m["architecture_review"]["ppc32_product_retained"])
        self.assertFalse(m["architecture_review"]["ppc64_product_widening_required"])

if __name__ == "__main__":
    unittest.main()
