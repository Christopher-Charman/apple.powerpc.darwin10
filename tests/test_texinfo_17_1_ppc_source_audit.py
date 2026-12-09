"""Static source audit for Apple's unchanged texinfo-17.1 PowerPC package."""
import bz2
import hashlib
import io
import json
import subprocess
import tarfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "src/powerpc/texinfo-17.1"
RR = ROOT / "src/releases/10.6.8/texinfo-17.1"
TREE = "cdbc8505978ada797a6f516985bea6c995737be9"
ARCHIVE_MD5 = "5060eb9af4b50ae138454eb8e682fd7d"
UPSTREAM_MD5 = "6ba369bbfe4afaa56122e65b3ee3a68c"
MANIFEST = ROOT / "patches/texinfo-17.1-ppc-source-audit.json"
LEOPARD = [f"10.5.{n}" for n in range(1, 9)]
SNOW = ["10.6"] + [f"10.6.{n}" for n in range(1, 9)]

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "texinfo"]
    if len(matches) != 1:
        raise AssertionError("expected one texinfo entry in " + version)
    return matches[0]["tag"]

def archive_members():
    data = (AR / "texinfo-4.8.tar.bz2").read_bytes()
    tf = tarfile.open(fileobj=io.BytesIO(data), mode="r:bz2")
    return data, tf

class Texinfo171PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/texinfo-17.1"), TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/texinfo-17.1"), TREE)
        self.assertEqual(
            g("diff", "--name-only", "HEAD:src/releases/10.6.8/texinfo-17.1",
              "HEAD:src/powerpc/texinfo-17.1"),
            "",
        )

    def test_release_lineage(self):
        for version in LEOPARD:
            self.assertEqual(release_tag(version), "texinfo-17", version)
        for version in SNOW:
            self.assertEqual(release_tag(version), "texinfo-17.1", version)

    def test_repacked_archive_is_pinned_and_contains_recorded_delta(self):
        data, tf = archive_members()
        self.assertEqual(hashlib.md5(data).hexdigest(), ARCHIVE_MD5)
        files = [m for m in tf.getmembers() if m.isfile()]
        self.assertEqual(len(files), 387)
        member = tf.getmember("texinfo-4.8/info/info.c")
        info = tf.extractfile(member).read().decode("latin-1")
        self.assertIn("if(errstr != NULL)", info)
        self.assertIn("xexit(1);", info)
        self.assertNotEqual(ARCHIVE_MD5, UPSTREAM_MD5)

    def test_archived_source_retains_generic_powerpc_discovery(self):
        _data, tf = archive_members()
        guess = tf.extractfile("texinfo-4.8/config.guess").read().decode("latin-1")
        sub = tf.extractfile("texinfo-4.8/config.sub").read().decode("latin-1")
        gettext = tf.extractfile("texinfo-4.8/intl/dcigettext.c").read().decode("latin-1")
        self.assertIn("unknown) UNAME_PROCESSOR=powerpc ;;", guess)
        self.assertIn("| powerpc | powerpc64 |", sub)
        self.assertIn("INTDIV0_RAISES_SIGFPE 0", gettext)

    def test_apple_patches_are_cpu_neutral(self):
        tokens = ("__ppc__", "__powerpc__", "powerpc", "ppc64", "__i386__", "__x86_64__")
        for path in sorted((AR / "patches").glob("*.patch")):
            text = path.read_text(encoding="latin-1").lower()
            for token in tokens:
                self.assertNotIn(token.lower(), text, str(path.relative_to(ROOT)))

    def test_xbs_architecture_flags_reach_gnu_build(self):
        top = (AR / "Makefile").read_text(encoding="latin-1")
        gnu = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/GNUSource.make").read_text(encoding="latin-1")
        common = (ROOT / "src/powerpc/CoreOSMakefiles-63/ReleaseControl/Common.make").read_text(encoding="latin-1")
        self.assertIn("include $(MAKEFILEPATH)/CoreOS/ReleaseControl/GNUSource.make", top)
        self.assertIn("$(Environment) $(Extra_Configure_Environment)", gnu)
        self.assertIn("Extra_Make_Flags ?= $(Environment)", gnu)
        self.assertIn("CC_Archs      = $(RC_ARCHS:%=-arch %)", common)
        self.assertIn('Environment += CFLAGS="$(CFLAGS)"', common)
        self.assertIn('Environment += LDFLAGS="$(LDFLAGS)"', common)

    def test_manifest_records_archive_provenance(self):
        m = json.loads(MANIFEST.read_text())
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["archive_provenance"]["repository_md5"], ARCHIVE_MD5)
        self.assertEqual(m["archive_provenance"]["plist_upstream_md5"], UPSTREAM_MD5)
        self.assertEqual(m["archive_provenance"]["differing_paths"], ["info/info.c"])
        self.assertFalse(m["archive_provenance"]["architecture_specific"])

if __name__ == "__main__":
    unittest.main()
