"""Static source audit for Apple's unchanged zip-11.1 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = "src/powerpc/zip-11.1"
RR = "src/releases/10.6.8/zip-11.1"
TREE = "4e728861d6b1a36ecefc34448a536cfaa59ad6b9"
MANIFEST = ROOT / "patches/zip-11.1-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "zip"]
    if len(matches) != 1:
        raise AssertionError("expected one zip entry in " + version)
    return matches[0]["tag"]

class Zip111PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:" + AR), TREE)
        self.assertEqual(g("rev-parse", "HEAD:" + RR), TREE)
        self.assertEqual(g("diff", "--name-only", "HEAD:" + RR, "HEAD:" + AR), "")
        self.assertEqual(len(g("ls-tree", "-r", "HEAD:" + AR).splitlines()), 11)

    def test_pinned_wrapper_patch_and_archive_blobs(self):
        expected = {
            "Makefile": "7d53284c9b807325c6c4c30f7b5893bffe541d46",
            "zip/Makefile": "ad0484da9a0eea042f51b792d16b58fbeb088bec",
            "zip/patch-Apple": "9d9236b2b83f029e515ca8edb996e22ba8dcf8a5",
            "zip/zip30.zip": "e7e3ad8e68dfe052fb3d052c2e2bd2b513910a1c",
            "unzip/Makefile": "fc2bd8358b7733f6e5011ecf3a09e5f6cc2ebbbf",
            "unzip/patch-unix_unix.c": "2d7827df0d6ed8194b012c91546a952cf249ce4f",
            "unzip/patch-quarantine": "88340a91fe95fd21ddd6b4a7f2fe3e715949ba86",
            "unzip/patch-CVE-2008-0888": "278dcd377c731a7be45c976c7b235998a12e04ac",
            "unzip/unzip552.tar.gz": "ef39c84a52fd0263a028953707818cb1037b0edb",
        }
        for path, sha in expected.items():
            self.assertEqual(g("rev-parse", "HEAD:" + AR + "/" + path), sha, path)

    def test_release_lineage(self):
        for n in range(1, 9):
            self.assertEqual(release_tag(f"10.5.{n}"), "zip-9")
        self.assertEqual(release_tag("10.6"), "zip-11.1")
        for n in range(1, 9):
            self.assertEqual(release_tag(f"10.6.{n}"), "zip-11.1")

    def test_snow_wrappers_propagate_xbs_flags(self):
        top = (ROOT / AR / "Makefile").read_text()
        self.assertIn("include $(CoreOSMakefiles)/Standard/Standard.make", top)

        z = (ROOT / AR / "zip/Makefile").read_text()
        self.assertIn('LOCAL_ZIP="-DLARGE_FILE_SUPPORT -Wall -Os -g -mdynamic-no-pic $(RC_CFLAGS)"', z)
        self.assertIn('BIND="$(CC) $(RC_CFLAGS)"', z)

        uz = (ROOT / AR / "unzip/Makefile").read_text()
        self.assertIn('LOC="-Wall -Os -g -mdynamic-no-pic $(RC_CFLAGS)"', uz)
        self.assertIn('LD="$(CC) $(RC_CFLAGS)"', uz)

    def test_apple_patch_text_has_no_architecture_selector(self):
        paths = [
            "zip/patch-Apple",
            "unzip/patch-unix_unix.c",
            "unzip/patch-quarantine",
            "unzip/patch-CVE-2008-0888",
        ]
        forbidden = ("__i386__", "__x86_64__", "__ppc__", "__ppc64__", "RC_ARCHS")
        for path in paths:
            data = (ROOT / AR / path).read_text(errors="replace")
            for token in forbidden:
                self.assertNotIn(token, data, path + " contains " + token)

    def test_manifest_records_bounded_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["apple_tag"]["tree_sha"], TREE)
        self.assertTrue(m["architecture_review"]["zip_passes_rc_cflags_to_compile_and_link"])
        self.assertTrue(m["architecture_review"]["unzip_passes_rc_cflags_to_compile_and_link"])
        self.assertTrue(m["architecture_review"]["leopard_wrapper_has_same_ppc_build_route"])
        self.assertFalse(m["architecture_review"]["intel_only_selector"])

if __name__ == "__main__":
    unittest.main()
