"""Static source audit for Apple's unchanged zip-11.1 PowerPC path."""
import hashlib
import json
import plistlib
import subprocess
import tarfile
import unittest
import zipfile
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
            "README": "875da60c19740e6f6338282e73d35ff0afb98e9d",
            "zip.plist": "70e6bfefb764a9d563411df58b8d68daa547cf02",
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


    def test_published_archives_and_selected_makefiles(self):
        zip_path = ROOT / AR / "zip/zip30.zip"
        unzip_path = ROOT / AR / "unzip/unzip552.tar.gz"

        self.assertEqual(
            hashlib.sha1(zip_path.read_bytes()).hexdigest(),
            "4f244128ee8fa3fc07eedfee3d4ac634dcabd492",
        )
        self.assertEqual(
            hashlib.sha1(unzip_path.read_bytes()).hexdigest(),
            "1831bd59b9e607a69052f83b263384895e2d4a19",
        )

        plist = plistlib.loads((ROOT / AR / "zip.plist").read_bytes())
        by_project = {entry["OpenSourceProject"]: entry for entry in plist}
        self.assertEqual(by_project["zip"]["OpenSourceVersion"], "3.0")
        self.assertEqual(
            by_project["zip"]["OpenSourceSHA1"],
            "4f244128ee8fa3fc07eedfee3d4ac634dcabd492",
        )
        self.assertEqual(by_project["unzip"]["OpenSourceVersion"], "5.52")
        self.assertEqual(
            by_project["unzip"]["OpenSourceSHA1"],
            "1831bd59b9e607a69052f83b263384895e2d4a19",
        )

        with zipfile.ZipFile(zip_path) as archive:
            names = archive.namelist()
            unix_make = [name for name in names if name.endswith("/unix/Makefile") or name == "unix/Makefile"]
            self.assertEqual(len(unix_make), 1)
            zip_unix = archive.read(unix_make[0]).decode("latin-1")
        generic = zip_unix.split("\ngeneric:", 1)[1].split("\n\n", 1)[0]
        self.assertNotIn("-arch i386", generic)
        self.assertNotIn("-arch x86_64", generic)

        with tarfile.open(unzip_path, "r:gz") as archive:
            members = [
                member for member in archive.getmembers()
                if member.isfile() and (member.name.endswith("/unix/Makefile") or member.name == "unix/Makefile")
            ]
            self.assertEqual(len(members), 1)
            extracted = archive.extractfile(members[0])
            self.assertIsNotNone(extracted)
            unzip_unix = extracted.read().decode("latin-1")
        macosx = unzip_unix.split("\nmacosx:", 1)[1].split("\n\n", 1)[0]
        self.assertIn("$(LOC)", macosx)
        self.assertNotIn("-arch i386", macosx)
        self.assertNotIn("-arch x86_64", macosx)
        self.assertIn("-arch i386", unzip_unix)  # unrelated legacy targets exist; not selected

    def test_stale_readme_does_not_override_actual_zip_3_source(self):
        readme = (ROOT / AR / "README").read_text()
        zip_make = (ROOT / AR / "zip/Makefile").read_text()
        self.assertIn("Zip 2.32", readme)
        self.assertIn("VERSION\t\t= 3.0", zip_make)

    def test_manifest_records_bounded_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["apple_tag"]["tree_sha"], TREE)
        self.assertTrue(m["architecture_review"]["zip_passes_rc_cflags_to_compile_and_link"])
        self.assertTrue(m["architecture_review"]["unzip_passes_rc_cflags_to_compile_and_link"])
        self.assertTrue(m["architecture_review"]["leopard_wrapper_has_same_ppc_build_route"])
        self.assertTrue(m["architecture_review"]["archive_sha1_matches_plist"])
        self.assertTrue(m["architecture_review"]["selected_archive_target_blocks_have_no_hardcoded_intel_arch"])
        self.assertTrue(m["architecture_review"]["stale_readme_version_not_build_authority"])
        self.assertEqual(m["metadata_discrepancy"]["effective_zip_version"], "3.0")
        self.assertFalse(m["architecture_review"]["intel_only_selector"])

if __name__ == "__main__":
    unittest.main()
